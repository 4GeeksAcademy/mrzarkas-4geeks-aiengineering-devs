"""Independent mathematical oracles for four real supply KPI tasks (BPP-TEST-001)."""
from copy import deepcopy
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

import pytest

from healthcore_business_performance import metrics, kpi_tasks
from app.telemetry.source_closure import (ClinicControl, CoverageInterval, SyntheticClosureControl,
    POLICY_HASH, digest, month_bounds, normalized, semantic)
from app.telemetry.supply_schemas import supply_event


def identity(number):
    return UUID(int=number)


def rehash(snapshot):
    for row in snapshot['inputs']:
        row['content_hash'] = digest(row['payload'])
    snapshot['reference']['records_processed'] = len(snapshot['inputs'])
    snapshot['reference']['input_hash'] = digest(sorted(
        [row['semantic_key'], row['content_hash']] for row in snapshot['inputs']))
    return snapshot


@pytest.fixture(autouse=True)
def forbid_external_io(monkeypatch):
    """A unit test must fail before opening a DB, network or Prefect client."""
    def forbidden(*args, **kwargs):
        raise AssertionError('Unit transformation attempted external IO')
    import socket
    import sqlalchemy.ext.asyncio
    from prefect import client
    monkeypatch.setattr(socket, 'create_connection', forbidden)
    monkeypatch.setattr(socket.socket, 'connect', forbidden)
    monkeypatch.setattr(sqlalchemy.ext.asyncio, 'create_async_engine', forbidden)
    monkeypatch.setattr(client.orchestration, 'get_client', forbidden)


def supply_snapshot(country='US'):
    start, end = month_bounds(datetime(2027, 8, 1, tzinfo=UTC))
    at = start.replace(day=10)
    clinic = identity(1 if country == 'US' else 2)
    common = dict(clinic_id=clinic, country=country, jurisdiction=country, environment='test',
        product_id=identity(3), product_category='ppe', quantity=1, unit='piece')
    currency = 'USD' if country == 'US' else 'GBP'
    costs = ['10.25', '20.50'] if country == 'US' else ['7.50']
    events = []
    for i, cost in enumerate(costs):
        events.append(supply_event(identity(10+i), at, 'inbound_order_created',
            dict(common, movement_id=identity(100+i), unit_cost=Decimal(cost),
                 total_cost=Decimal(cost), currency=currency, vendor_id=None)))
    for i, (department, quantity) in enumerate([('general_consultation', 9), ('chronic_care', 1)]):
        events.append(supply_event(identity(20+i), at, 'outbound_order_created',
            dict(common, movement_id=identity(200+i), department=department, quantity=quantity)))
    for i in range(2):
        events.append(supply_event(identity(30+i), at, 'stock_threshold_triggered',
            dict(common, episode_id=identity(300+i), reorder_point=3)))
        events.append(supply_event(identity(40+i), at, 'supply_expiry_flagged',
            dict(common, lot_id=identity(400+i), expiry_date=start.replace(day=20).date())))
    control = SyntheticClosureControl(instance_id=identity(500), environment='test', country=country,
        month_start=start, catalogue_digest='a'*64, evidence_digest='b'*64,
        clinics=(ClinicControl(clinic_id=clinic, intervals=(CoverageInterval(start=start, end=end),),
            expected=(len(costs), 2, 2, 2)),))
    inputs = [dict(semantic_key='|'.join(semantic(e)), source_row_id=str(identity(1000+i)),
        event_id=str(e.eventId), content_hash=digest(normalized(e)), payload=normalized(e)) for i, e in enumerate(events)]
    return rehash(dict(reference=dict(run_id=str(identity(600)), status='Extracted', environment='test',
        country=country, policy_hash=POLICY_HASH, period={'from':start.isoformat(), 'to':end.isoformat()},
        source_control=control.model_dump(mode='json')), inputs=inputs))


@pytest.mark.parametrize('country,expected', [('US','30.75'), ('UK','7.5')])
def test_supply_cost_per_clinic(country, expected):
    """BPP-TRF-002: two US purchases 10.25+20.50=30.75; UK 7.50 stays GBP."""
    facts = metrics.prepare_clinic_supply_facts(supply_snapshot(country))
    assert kpi_tasks.supply_cost_per_clinic_task.fn(facts) == {facts['clinic_ids'][0]:expected}
    assert facts['currency'] == ('USD' if country == 'US' else 'GBP')


def test_supply_consumption_volume():
    """BPP-TRF-003: quantities 9 and 1 are two events; departments 1+1=2."""
    facts = metrics.prepare_clinic_supply_facts(supply_snapshot())
    clinic = facts['clinic_ids'][0]
    assert kpi_tasks.supply_consumption_volume_task.fn(facts) == dict(counts={clinic:2},
        department_counts={clinic:{'general_consultation':1, 'chronic_care':1}})


def test_critical_stockout_frequency():
    """BPP-TRF-004: two different crossings remain 2 after a canonical copy."""
    snapshot = supply_snapshot()
    snapshot['inputs'].append(deepcopy(snapshot['inputs'][4]))
    facts = metrics.prepare_clinic_supply_facts(rehash(snapshot))
    assert kpi_tasks.critical_stockout_frequency_task.fn(facts) == {facts['clinic_ids'][0]:2}


def test_expiry_risk_count():
    """BPP-TRF-005: two distinct lots and a repeated canonical flag yield 2."""
    snapshot = supply_snapshot()
    snapshot['inputs'].append(deepcopy(snapshot['inputs'][-1]))
    facts = metrics.prepare_clinic_supply_facts(rehash(snapshot))
    assert kpi_tasks.expiry_risk_count_task.fn(facts) == {facts['clinic_ids'][0]:2}


@pytest.mark.parametrize('mutation', ['null_cost', 'nan', 'float', 'missing_episode', 'missing_lot',
    'outside_month', 'naive_timestamp', 'unknown_department', 'wrong_country', 'conflict', 'missing_field'])
def test_defensive_invalid_supply_facts(mutation):
    """BPP-TRF-006: incomplete or invalid facts must never become a zero KPI."""
    snapshot = supply_snapshot()
    first = snapshot['inputs'][0]['payload']
    if mutation == 'null_cost': first['properties']['total_cost'] = None
    elif mutation == 'nan': first['properties']['total_cost'] = 'NaN'
    elif mutation == 'float': first['properties']['total_cost'] = 10.25
    elif mutation == 'missing_episode': snapshot['inputs'][4]['payload']['properties'].pop('episode_id')
    elif mutation == 'missing_lot': snapshot['inputs'][-1]['payload']['properties']['lot_id'] = None
    elif mutation == 'outside_month': first['timestamp'] = '2027-09-01T00:00:00+00:00'
    elif mutation == 'naive_timestamp': first['timestamp'] = '2027-08-10T00:00:00'
    elif mutation == 'unknown_department': snapshot['inputs'][2]['payload']['properties']['department'] = 'invalid'
    elif mutation == 'wrong_country': first['properties']['country'] = 'UK'
    elif mutation == 'missing_field': first['properties'].pop('clinic_id')
    else:
        extra = deepcopy(snapshot['inputs'][0])
        extra['payload']['properties'].update(unit_cost='11', total_cost='11')
        snapshot['inputs'].append(extra)
    with pytest.raises(metrics.MetricsInvalid):
        kpi_tasks.calculate_clinic_supply_tasks(rehash(snapshot))


def test_defensive_empty_requires_coverage():
    """BPP-TRF-006: zero comes from an attested empty month, never a coverage gap."""
    snapshot = supply_snapshot()
    snapshot['inputs'] = []
    clinic_control = snapshot['reference']['source_control']['clinics'][0]
    clinic_control['expected'] = [0,0,0,0]
    pack = kpi_tasks.calculate_clinic_supply_tasks(rehash(snapshot))
    assert pack['rows'][0]['total_supply_cost'] == '0'
    assert tuple(pack['rows'][0][k] for k in ('supply_consumption_count','critical_stockout_count','expiry_risk_count')) == (0,0,0)
    clinic_control['intervals'] = []
    with pytest.raises(metrics.MetricsInvalid, match='COVERAGE_GAP'):
        kpi_tasks.calculate_clinic_supply_tasks(snapshot)


def test_four_distinct_tasks_and_direct_pack_equivalence():
    """BPP-TEST-001/REG-001: four real tasks share the same complete pure pack."""
    tasks = (kpi_tasks.supply_cost_per_clinic_task, kpi_tasks.supply_consumption_volume_task,
             kpi_tasks.critical_stockout_frequency_task, kpi_tasks.expiry_risk_count_task)
    assert len({t.name for t in tasks}) == 4
    snapshot = supply_snapshot()
    before = deepcopy(snapshot)
    assert kpi_tasks.calculate_clinic_supply_tasks(snapshot) == metrics.calculate_metrics(snapshot)
    assert snapshot == before


@pytest.mark.parametrize('task', [kpi_tasks.supply_cost_per_clinic_task, kpi_tasks.supply_consumption_volume_task,
    kpi_tasks.critical_stockout_frequency_task, kpi_tasks.expiry_risk_count_task])
def test_defensive_task_rejects_malformed_prepared_input(task):
    """BPP-TRF-006: every task rejects a malformed prepared contract."""
    with pytest.raises(metrics.MetricsInvalid, match='INVALID_SUPPLY_FACTS'):
        task.fn({'events':(), 'clinic_ids':[]})
