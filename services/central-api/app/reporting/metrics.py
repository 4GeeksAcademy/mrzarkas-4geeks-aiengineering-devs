"""Pure supply KPI calculation from a verified immutable synthetic snapshot."""
import json
from datetime import UTC, datetime
from decimal import Decimal, DecimalException, Inexact, Rounded, localcontext
from uuid import UUID

from app.telemetry.source_closure import (DEPARTMENTS, NAMES, POLICY_HASH, SyntheticClosureControl,
    covered, digest, month_bounds, normalized, quality, semantic)
from app.telemetry.supply_schemas import SUPPLY_MODELS

CALCULATION_VERSION = 'clinic-supply-v1'
INTEGER_MAX = 2**31 - 1


class MetricsInvalid(ValueError):
    """Fixed code only: never include source payload, patient data or secrets."""


def decimal_text(value):
    with localcontext() as arithmetic:
        arithmetic.prec = 60
        return format(value.normalize(), 'f')


def valid_money(value, precision):
    # Immutable Inventory unit/total costs are NUMERIC(18,6)/(38,6).
    if not value.is_finite() or value < 0 or value >= Decimal(10)**(precision-6):
        return False
    return value == value.quantize(Decimal('0.000001'))


def output_digest(rows, department_counts, *, country, month_start, catalogue_digest):
    return digest(dict(calculation_version=CALCULATION_VERSION, policy_hash=POLICY_HASH,
        country=country, month_start=month_start, catalogue_digest=catalogue_digest,
        rows=rows, department_counts=department_counts))


def calculate_metrics(snapshot):
    """No database, source lookup, clock, mutation or currency conversion."""
    try:
        return _calculate(snapshot)
    except MetricsInvalid:
        raise
    except Exception:
        raise MetricsInvalid('INVALID_SNAPSHOT') from None


def _calculate(snapshot):
    reference, inputs = snapshot['reference'], snapshot['inputs']
    if reference['status'] != 'Extracted' or reference['policy_hash'] != POLICY_HASH:
        raise MetricsInvalid('SNAPSHOT_NOT_READY')
    control = SyntheticClosureControl.model_validate(reference['source_control'])
    start, end = month_bounds(datetime.fromisoformat(reference['period']['from']))
    if (reference['period']['to'] != end.isoformat() or start != control.month_start.astimezone(UTC)
        or reference['environment'] != control.environment or reference['country'] != control.country
        or not control.clinics or start.year != 2027):
        raise MetricsInvalid('SCOPE_INVALID')
    if any(not covered(row.intervals, start, end) for row in control.clinics):
        raise MetricsInvalid('COVERAGE_GAP')
    if reference['records_processed'] != len(inputs):
        raise MetricsInvalid('INPUT_COUNT_MISMATCH')
    if digest(sorted([[row['semantic_key'], row['content_hash']] for row in inputs])) != reference['input_hash']:
        raise MetricsInvalid('INPUT_HASH_MISMATCH')
    clinics = {str(row.clinic_id): row for row in control.clinics}
    country, currency = control.country, 'USD' if control.country == 'US' else 'GBP'
    facts, identities = {}, {}
    required = {'semantic_key', 'source_row_id', 'event_id', 'content_hash', 'payload'}
    for row in inputs:
        if set(row) != required or digest(row['payload']) != row['content_hash']:
            raise MetricsInvalid('INPUT_INVALID')
        UUID(row['source_row_id'])
        identity = str(UUID(row['event_id']))
        value = row['payload']
        name = value['event_type']
        if name not in NAMES:
            raise MetricsInvalid('EVENT_TYPE_INVALID')
        event = SUPPLY_MODELS[name].model_validate_json(json.dumps(dict(value, eventId=identity)))
        props, key, signature = event.properties, '|'.join(semantic(event)), digest(normalized(event))
        if normalized(event) != value or key != row['semantic_key']:
            raise MetricsInvalid('INPUT_INVALID')
        if (str(props.clinic_id) not in clinics or props.country != country or props.jurisdiction != country
            or props.environment != control.environment or not start <= event.timestamp.astimezone(UTC) < end):
            raise MetricsInvalid('EVENT_SCOPE_INVALID')
        if not quality(event):
            raise MetricsInvalid('EVENT_QUALITY_INVALID')
        if name == NAMES[0]:
            if not all(isinstance(value['properties'][field], str) for field in ('unit_cost', 'total_cost')):
                raise MetricsInvalid('COST_REQUIRES_DECIMAL_TEXT')
            with localcontext() as arithmetic:
                arithmetic.prec = 60
                if not valid_money(props.unit_cost, 18) or not valid_money(props.total_cost, 38):
                    raise MetricsInvalid('COST_OUT_OF_SOURCE_RANGE')
        if identity in identities and identities[identity] != signature or key in facts and facts[key][0] != signature:
            raise MetricsInvalid('CONFLICTING_EVENT')
        identities[identity] = signature
        facts[key] = (signature, event)
    rows, departments, expected_counts, episodes, lots, lot_products = {}, {}, {}, {}, {}, {}
    for clinic in sorted(clinics):
        rows[clinic] = dict(clinic_id=clinic, country=country, month_start=start.date().isoformat(),
            total_supply_cost=Decimal(0), supply_consumption_count=0, critical_stockout_count=0,
            expiry_risk_count=0, currency=currency)
        departments[clinic] = {department: 0 for department in DEPARTMENTS}
        expected_counts[clinic], episodes[clinic], lots[clinic] = [0, 0, 0, 0], set(), set()
    try:
        with localcontext() as arithmetic:
            arithmetic.prec = 60
            arithmetic.traps[Inexact] = True
            arithmetic.traps[Rounded] = True
            for key in sorted(facts):
                _, event = facts[key]
                props, name = event.properties, event.event_type
                clinic = str(props.clinic_id)
                expected_counts[clinic][NAMES.index(name)] += 1
                if name == NAMES[0]:
                    rows[clinic]['total_supply_cost'] += props.total_cost
                elif name == NAMES[1]:
                    rows[clinic]['supply_consumption_count'] += 1
                    departments[clinic][props.department] += 1
                elif name == NAMES[2]:
                    episodes[clinic].add(props.episode_id)
                else:
                    lot_key = (clinic, props.lot_id)
                    if lot_key in lot_products and lot_products[lot_key] != props.product_id:
                        raise MetricsInvalid('LOT_PRODUCT_CONFLICT')
                    lot_products[lot_key] = props.product_id
                    lots[clinic].add(props.lot_id)
    except DecimalException:
        raise MetricsInvalid('ARITHMETIC_PRECISION_LOSS') from None
    for clinic, row in rows.items():
        row['critical_stockout_count'], row['expiry_risk_count'] = len(episodes[clinic]), len(lots[clinic])
        declared = clinics[clinic].projected_expected if control.revisions else clinics[clinic].expected
        if declared is None or tuple(expected_counts[clinic]) != declared:
            raise MetricsInvalid('ACTIVITY_NOT_RECONCILED')
        if sum(departments[clinic].values()) != row['supply_consumption_count']:
            raise MetricsInvalid('DEPARTMENT_NOT_RECONCILED')
        if any(row[name] > INTEGER_MAX for name in ('supply_consumption_count', 'critical_stockout_count', 'expiry_risk_count')):
            raise MetricsInvalid('COUNT_OVERFLOW')
        row['total_supply_cost'] = decimal_text(row['total_supply_cost'])
    values = list(rows.values())
    return dict(rows=values, department_counts=departments, calculation_version=CALCULATION_VERSION,
        country=country, month_start=start.date().isoformat(), catalogue_digest=control.catalogue_digest,
        output_hash=output_digest(values, departments, country=country,
            month_start=start.date().isoformat(), catalogue_digest=control.catalogue_digest))
