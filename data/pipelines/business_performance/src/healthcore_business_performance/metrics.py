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


def prepare_clinic_supply_facts(snapshot):
    """Validate a snapshot once and return canonical in-memory supply facts."""
    try:
        return _prepare_clinic_supply_facts(snapshot)
    except MetricsInvalid:
        raise
    except Exception:
        raise MetricsInvalid('INVALID_SNAPSHOT') from None


def _prepare_clinic_supply_facts(snapshot):
    reference, inputs = snapshot['reference'], snapshot['inputs']
    if reference['status'] != 'Extracted' or reference['policy_hash'] != POLICY_HASH:
        raise MetricsInvalid('SNAPSHOT_NOT_READY')
    control = SyntheticClosureControl.model_validate(reference['source_control'])
    start, end = month_bounds(datetime.fromisoformat(reference['period']['from']))
    if (reference['period']['to'] != end.isoformat() or start != control.month_start.astimezone(UTC)
        or reference['environment'] != control.environment or reference['country'] != control.country
        or not control.clinics):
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
    events = tuple(facts[key][1] for key in sorted(facts))
    expected_counts = {clinic: [0, 0, 0, 0] for clinic in clinics}
    for event in events:
        expected_counts[str(event.properties.clinic_id)][NAMES.index(event.event_type)] += 1
    for clinic, declared in clinics.items():
        counts = declared.projected_expected if control.revisions else declared.expected
        if counts is None or tuple(expected_counts[clinic]) != counts:
            raise MetricsInvalid('ACTIVITY_NOT_RECONCILED')
    return dict(events=events, clinic_ids=tuple(sorted(clinics)), country=country,
        currency=currency, month_start=start.date().isoformat(), catalogue_digest=control.catalogue_digest)


def clinic_supply_events(facts, event_type):
    """Only prepared, typed facts may enter a KPI calculation."""
    try:
        clinics, events = facts['clinic_ids'], facts['events']
        if not isinstance(clinics, tuple) or not clinics or len(set(clinics)) != len(clinics):
            raise MetricsInvalid('INVALID_SUPPLY_FACTS')
        if not isinstance(events, tuple):
            raise MetricsInvalid('INVALID_SUPPLY_FACTS')
        for event in events:
            if (event.event_type not in NAMES or not isinstance(event, SUPPLY_MODELS[event.event_type])
                    or str(event.properties.clinic_id) not in clinics):
                raise MetricsInvalid('INVALID_SUPPLY_FACTS')
        return tuple(event for event in events if event.event_type == event_type)
    except MetricsInvalid:
        raise
    except Exception:
        raise MetricsInvalid('INVALID_SUPPLY_FACTS') from None


def supply_cost_per_clinic(facts):
    events = clinic_supply_events(facts, NAMES[0])
    totals = {clinic: Decimal(0) for clinic in facts['clinic_ids']}
    try:
        with localcontext() as arithmetic:
            arithmetic.prec = 60
            arithmetic.traps[Inexact] = True
            arithmetic.traps[Rounded] = True
            for event in events:
                totals[str(event.properties.clinic_id)] += event.properties.total_cost
    except (DecimalException, TypeError):
        raise MetricsInvalid('ARITHMETIC_PRECISION_LOSS') from None
    return {clinic: decimal_text(value) for clinic, value in totals.items()}


def supply_consumption_volume(facts):
    events = clinic_supply_events(facts, NAMES[1])
    counts = {clinic: 0 for clinic in facts['clinic_ids']}
    departments = {clinic: {department: 0 for department in DEPARTMENTS} for clinic in counts}
    for event in events:
        clinic, department = str(event.properties.clinic_id), event.properties.department
        if department not in DEPARTMENTS:
            raise MetricsInvalid('EVENT_QUALITY_INVALID')
        counts[clinic] += 1
        departments[clinic][department] += 1
    return dict(counts=counts, department_counts=departments)


def critical_stockout_frequency(facts):
    events = clinic_supply_events(facts, NAMES[2])
    episodes = {clinic: set() for clinic in facts['clinic_ids']}
    for event in events:
        episodes[str(event.properties.clinic_id)].add(event.properties.episode_id)
    return {clinic: len(values) for clinic, values in episodes.items()}


def expiry_risk_count(facts):
    events = clinic_supply_events(facts, NAMES[3])
    lots = {clinic: set() for clinic in facts['clinic_ids']}
    products = {}
    for event in events:
        props = event.properties
        clinic = str(props.clinic_id)
        key = (clinic, props.lot_id)
        if key in products and products[key] != props.product_id:
            raise MetricsInvalid('LOT_PRODUCT_CONFLICT')
        products[key] = props.product_id
        lots[clinic].add(props.lot_id)
    return {clinic: len(values) for clinic, values in lots.items()}


def assemble_clinic_supply_metrics(facts, costs, consumption, stockouts, expiry):
    """Finalize the same monthly contract and hash for direct and task callers."""
    departments = consumption['department_counts']
    rows = []
    for clinic in facts['clinic_ids']:
        row = dict(clinic_id=clinic, country=facts['country'], month_start=facts['month_start'],
            total_supply_cost=costs[clinic], supply_consumption_count=consumption['counts'][clinic],
            critical_stockout_count=stockouts[clinic], expiry_risk_count=expiry[clinic], currency=facts['currency'])
        if sum(departments[clinic].values()) != row['supply_consumption_count']:
            raise MetricsInvalid('DEPARTMENT_NOT_RECONCILED')
        if any(row[name] > INTEGER_MAX for name in ('supply_consumption_count', 'critical_stockout_count', 'expiry_risk_count')):
            raise MetricsInvalid('COUNT_OVERFLOW')
        rows.append(row)
    return dict(rows=rows, department_counts=departments, calculation_version=CALCULATION_VERSION,
        country=facts['country'], month_start=facts['month_start'], catalogue_digest=facts['catalogue_digest'],
        output_hash=output_digest(rows, departments, country=facts['country'],
            month_start=facts['month_start'], catalogue_digest=facts['catalogue_digest']))


def calculate_metrics(snapshot):
    """No database, source lookup, clock, mutation or currency conversion."""
    try:
        facts = prepare_clinic_supply_facts(snapshot)
        return assemble_clinic_supply_metrics(facts, supply_cost_per_clinic(facts),
            supply_consumption_volume(facts), critical_stockout_frequency(facts), expiry_risk_count(facts))
    except MetricsInvalid:
        raise
    except Exception:
        raise MetricsInvalid('INVALID_SNAPSHOT') from None
