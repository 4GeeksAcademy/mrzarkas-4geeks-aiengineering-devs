"""Pure golden KPI, completeness and exact-decimal contract validation."""
from copy import deepcopy
from datetime import UTC, datetime
from decimal import Decimal, localcontext
from uuid import uuid4

import pytest

from app.reference_data import seed
from healthcore_business_performance.metrics import MetricsInvalid, calculate_metrics
from app.telemetry.source_closure import POLICY_HASH, digest, month_bounds, normalized, semantic
from app.telemetry.supply_schemas import supply_event
from test_source_closure_integration import control


def rehash(snapshot):
    for row in snapshot['inputs']:
        row['content_hash'] = digest(row['payload'])
    snapshot['reference']['records_processed'] = len(snapshot['inputs'])
    snapshot['reference']['input_hash'] = digest(sorted([[row['semantic_key'], row['content_hash']] for row in snapshot['inputs']]))
    return snapshot


def golden(region='US'):
    month, at = datetime(2027, 8, 1, tzinfo=UTC), datetime(2027, 8, 10, tzinfo=UTC)
    clinic = seed.US_CLINIC if region == 'US' else seed.UK_CLINIC
    currency = 'USD' if region == 'US' else 'GBP'
    common = dict(jurisdiction=region, country=region, environment='test', clinic_id=clinic,
        product_id=uuid4(), product_category='ppe', quantity=1, unit='piece')
    events = []
    costs = ('10.25', '20.50') if region == 'US' else ('7.50',)
    for cost in costs:
        events.append(supply_event(uuid4(), at, 'inbound_order_created', dict(common,
            movement_id=uuid4(), unit_cost=Decimal(cost), total_cost=Decimal(cost), currency=currency, vendor_id=None)))
    for department, quantity in [('general_consultation', 9), ('chronic_care', 1)]:
        events.append(supply_event(uuid4(), at, 'outbound_order_created', dict(common,
            movement_id=uuid4(), department=department, quantity=quantity)))
    events.append(supply_event(uuid4(), at, 'stock_threshold_triggered', dict(common, episode_id=uuid4(), reorder_point=3)))
    events.append(supply_event(uuid4(), at, 'supply_expiry_flagged', dict(common, lot_id=uuid4(), expiry_date=month.replace(day=20).date())))
    approved = control(region, month, (len(costs), 2, 1, 1))
    start, end = month_bounds(month)
    rows = [dict(semantic_key='|'.join(semantic(event)), source_row_id=str(uuid4()),
        event_id=str(event.eventId), content_hash=digest(normalized(event)), payload=normalized(event)) for event in events]
    snapshot = dict(reference=dict(run_id=str(uuid4()), status='Extracted', environment='test', country=region,
        policy_hash=POLICY_HASH, period={'from': start.isoformat(), 'to': end.isoformat()},
        source_control=approved.model_dump(mode='json')), inputs=rows)
    return rehash(snapshot)


@pytest.mark.parametrize('region,cost', [('US', '30.75'), ('UK', '7.5')])
def test_golden_four_kpi_currency_and_department_reconciliation(region, cost):
    snapshot = golden(region)
    result = calculate_metrics(snapshot)
    row = result['rows'][0]
    assert row['total_supply_cost'] == cost
    assert (row['supply_consumption_count'], row['critical_stockout_count'], row['expiry_risk_count']) == (2, 1, 1)
    assert row['currency'] == ('USD' if region == 'US' else 'GBP')
    assert result['department_counts'][row['clinic_id']] == {'general_consultation': 1, 'chronic_care': 1}
    assert row['month_start'] == '2027-08-01'
    assert set(row) == {'clinic_id', 'country', 'month_start', 'total_supply_cost', 'supply_consumption_count',
                        'critical_stockout_count', 'expiry_risk_count', 'currency'}


def test_duplicate_order_and_run_id_do_not_change_metrics_or_output_hash():
    original = golden()
    expected = calculate_metrics(original)
    replay = deepcopy(original)
    replay['inputs'] += [deepcopy(original['inputs'][i]) for i in (0, -2, -1)]
    replay['inputs'].reverse()
    replay['reference']['run_id'] = str(uuid4())
    assert calculate_metrics(rehash(replay)) == expected


def test_zero_month_requires_explicit_full_coverage_and_catalogue():
    snapshot = golden()
    snapshot['inputs'] = []
    snapshot['reference']['source_control']['clinics'][0]['expected'] = [0, 0, 0, 0]
    snapshot = rehash(snapshot)
    row = calculate_metrics(snapshot)['rows'][0]
    assert row['total_supply_cost'] == '0' and row['supply_consumption_count'] == row['critical_stockout_count'] == row['expiry_risk_count'] == 0
    snapshot['reference']['source_control']['clinics'][0]['intervals'] = []
    with pytest.raises(MetricsInvalid, match='COVERAGE_GAP'):
        calculate_metrics(snapshot)


@pytest.mark.parametrize('mutation', ['null_cost', 'nan', 'float', 'wrong_currency', 'wrong_clinic',
    'unknown_department', 'missing_episode', 'missing_lot', 'legacy_alias', 'out_of_period',
    'negative_cost', 'cost_overflow', 'extra_payload', 'incomplete', 'bad_hash', 'missing_activity'])
def test_invalid_source_never_becomes_zero_or_partial_metrics(mutation):
    snapshot = golden()
    first = snapshot['inputs'][0]
    if mutation == 'null_cost': first['payload']['properties']['total_cost'] = None
    elif mutation == 'nan': first['payload']['properties']['total_cost'] = 'NaN'
    elif mutation == 'float': first['payload']['properties']['total_cost'] = 10.25
    elif mutation == 'wrong_currency': first['payload']['properties']['currency'] = 'GBP'
    elif mutation == 'wrong_clinic': first['payload']['properties']['clinic_id'] = str(uuid4())
    elif mutation == 'unknown_department': snapshot['inputs'][2]['payload']['properties']['department'] = 'unknown'
    elif mutation == 'missing_episode': snapshot['inputs'][-2]['payload']['properties']['episode_id'] = None
    elif mutation == 'missing_lot': snapshot['inputs'][-1]['payload']['properties']['lot_id'] = None
    elif mutation == 'legacy_alias': first['payload']['event_type'] = 'inbound_order_completed'
    elif mutation == 'out_of_period': first['payload']['timestamp'] = '2027-09-01T00:00:00+00:00'
    elif mutation == 'negative_cost': first['payload']['properties'].update(unit_cost='-1', total_cost='-1')
    elif mutation == 'cost_overflow': first['payload']['properties'].update(unit_cost='1E+33', total_cost='1E+33')
    elif mutation == 'extra_payload': first['payload']['properties']['unapproved'] = 'SYNTHETIC_EXTRA'
    elif mutation == 'incomplete': snapshot['reference']['status'] = 'Incomplete'
    elif mutation == 'missing_activity': snapshot['inputs'].pop()
    rehash(snapshot)
    if mutation == 'bad_hash': snapshot['reference']['input_hash'] = '0' * 64
    with pytest.raises(MetricsInvalid) as error:
        calculate_metrics(snapshot)
    assert 'SYNTHETIC_EXTRA' not in str(error.value) and 'NaN' not in str(error.value)


def test_conflicting_event_identity_blocks_instead_of_choosing_one_variant():
    snapshot = golden()
    conflict = deepcopy(snapshot['inputs'][0])
    conflict['payload']['properties'].update(unit_cost='11', total_cost='11')
    snapshot['inputs'].append(conflict)
    with pytest.raises(MetricsInvalid, match='CONFLICTING_EVENT'):
        calculate_metrics(rehash(snapshot))


def test_exact_sum_at_source_numeric_limits_ignores_ambient_decimal_precision():
    snapshot = golden()
    snapshot['inputs'][0]['payload']['properties'].update(quantity=10**18,
        unit_cost='999999999999.999999', total_cost='999999999999999999000000000000')
    snapshot['inputs'][1]['payload']['properties'].update(unit_cost='0.000001', total_cost='0.000001')
    # Reproduce the extractor's canonical Decimal representation (which can use
    # scientific notation), rather than forging a non-normalized input payload.
    import json
    from app.telemetry.supply_schemas import SUPPLY_MODELS
    for row in snapshot['inputs'][:2]:
        event = SUPPLY_MODELS['inbound_order_created'].model_validate_json(json.dumps(
            dict(row['payload'], eventId=row['event_id'])))
        row['payload'] = normalized(event)
    with localcontext() as ambient:
        ambient.prec = 9
        result = calculate_metrics(rehash(snapshot))
    assert result['rows'][0]['total_supply_cost'] == '999999999999999999000000000000.000001'


def test_one_lot_cannot_be_assigned_to_conflicting_products():
    snapshot = golden()
    conflicting = deepcopy(snapshot['inputs'][-1])
    conflicting['event_id'] = str(uuid4())
    conflicting['payload']['properties']['product_id'] = str(uuid4())
    import json
    from app.telemetry.supply_schemas import SUPPLY_MODELS
    event = SUPPLY_MODELS['supply_expiry_flagged'].model_validate_json(json.dumps(
        dict(conflicting['payload'], eventId=conflicting['event_id'])))
    conflicting['semantic_key'] = '|'.join(semantic(event))
    snapshot['inputs'].append(conflicting)
    snapshot['reference']['source_control']['clinics'][0]['expected'][-1] = 2
    with pytest.raises(MetricsInvalid, match='LOT_PRODUCT_CONFLICT'):
        calculate_metrics(rehash(snapshot))


def test_ratified_expiry_count_matches_unique_canonical_flags_for_one_lot():
    snapshot = golden()
    original = calculate_metrics(snapshot)['rows'][0]['expiry_risk_count']
    repeat = deepcopy(snapshot['inputs'][-1])
    repeat['event_id'] = str(uuid4())
    snapshot['inputs'].append(repeat)
    # Two capture IDs of the same canonical flag still describe one lot/month.
    result = calculate_metrics(rehash(snapshot))
    assert original == result['rows'][0]['expiry_risk_count'] == 1
