"""Internal synthetic source closure. No HTTP, KPI publication or orchestration.

Controls are explicit test attestations, not inferred operational coverage. A
Complete result applies only to the captured snapshot and declared catalogue.
"""
import hashlib
import json
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from decimal import Decimal, localcontext
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator, model_serializer
from sqlalchemy import Text, case, cast, func, or_, select, text
from sqlalchemy.dialects.postgresql import ARRAY, insert

from app.inventory.models import InventoryLot, InventoryMovement
from app.inventory.threshold_models import InventoryThresholdTransition
from app.reference_data.models import Clinic, Jurisdiction
from app.telemetry.mapping import map_event
from app.telemetry.models import SourceClosureManifest, SupplyOutbox, TelemetryIngestion, TelemetryRecord
from app.telemetry.repository import content_hash
from app.telemetry.supply_facts import movement_event, threshold_event
from app.telemetry.supply_schemas import PROPERTIES, SUPPLY_MODELS
from app.reporting.source_revision_models import ApprovedSourceRevision

NAMES = ('inbound_order_created', 'outbound_order_created', 'stock_threshold_triggered', 'supply_expiry_flagged')
POLICY_HASH = '93745d8cf7d062b55742bb18e89ebb6875ad529c181dc167fb8d6331bec886e5'
CALENDAR = 'reference2027-20261217'
UTC_MONTHS = 'utc-months-v1'
DEPARTMENTS = ('general_consultation', 'chronic_care')
Digest = str


class CoverageInterval(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    start: datetime
    end: datetime

    @model_validator(mode='after')
    def valid(self):
        if self.start.tzinfo is None or self.end.tzinfo is None or self.start >= self.end:
            raise ValueError('Invalid coverage interval')
        return self


class ClinicControl(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    clinic_id: UUID
    intervals: tuple[CoverageInterval, ...]
    # Denominators from an independent synthetic source control, not captures.
    expected: tuple[int, int, int, int]
    projected_expected: tuple[int, int, int, int] | None = None

    @model_validator(mode='after')
    def valid(self):
        if any(value < 0 for value in self.expected):
            raise ValueError('Invalid source denominator')
        if self.projected_expected is not None and any(type(value) is not int or value < 0 for value in self.projected_expected):
            raise ValueError('Invalid projected denominator')
        return self

    @model_serializer(mode='wrap')
    def sparse_projection(self, handler):
        value = handler(self)
        if self.projected_expected is None:
            value.pop('projected_expected', None)
        return value


class SyntheticClosureControl(BaseModel):
    """Trusted internal test input. Not an authenticated real source certificate."""
    model_config = ConfigDict(extra='forbid', frozen=True)
    source: Literal['synthetic_inventory'] = 'synthetic_inventory'
    instance_id: UUID
    environment: Literal['development', 'test']
    country: Literal['US', 'UK']
    month_start: datetime
    catalogue_digest: Digest = Field(pattern=r'^[0-9a-f]{64}$')
    evidence_digest: Digest = Field(pattern=r'^[0-9a-f]{64}$')
    clinics: tuple[ClinicControl, ...]
    departments: tuple[str, ...] = DEPARTMENTS
    manual_backfill_digest: Digest | None = Field(default=None, pattern=r'^[0-9a-f]{64}$')
    revisions: tuple[ApprovedSourceRevision, ...] = ()
    revision_policy: Literal['explicit-source-hash-v1'] = 'explicit-source-hash-v1'

    @model_validator(mode='after')
    def valid(self):
        month_bounds(self.month_start)
        ids = [row.clinic_id for row in self.clinics]
        if len(ids) != len(set(ids)) or tuple(sorted(self.departments)) != tuple(sorted(DEPARTMENTS)):
            raise ValueError('Invalid synthetic catalogue')
        return self

    @model_serializer(mode='wrap')
    def preserve_plain_controls(self, handler):
        value = handler(self)
        if not self.revisions:
            value.pop('revisions', None)
            value.pop('revision_policy', None)
        return value


class ClosureUnavailable(RuntimeError):
    pass


def month_bounds(start):
    if start.tzinfo is None:
        raise ValueError('Month requires UTC timezone')
    start = start.astimezone(UTC)
    if start.day != 1 or any((start.hour, start.minute, start.second, start.microsecond)):
        raise ValueError('Month must start at UTC midnight')
    end = start.replace(year=start.year + 1, month=1) if start.month == 12 else start.replace(month=start.month + 1)
    return start, end


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def semantic(event):
    props = event.properties
    if event.event_type in NAMES[:2]:
        identity = str(props.movement_id)
    elif event.event_type == NAMES[2]:
        identity = str(props.episode_id)
    else:
        identity = '|'.join(map(str, (props.clinic_id, props.product_id, props.lot_id,
                                    event.timestamp.astimezone(UTC).strftime('%Y-%m'))))
    return event.event_type, identity


def normalized(event):
    value = event.model_dump(mode='json', exclude={'eventId', 'sessionId', 'userId', 'requestId'})
    value['timestamp'] = event.timestamp.astimezone(UTC).isoformat()
    for key in ('unit_cost', 'total_cost'):
        if value['properties'].get(key) is not None:
            with localcontext() as arithmetic:
                arithmetic.prec = 50
                value['properties'][key] = str(Decimal(value['properties'][key]).normalize())
    return value


def quality(event):
    props = event.properties
    if props.product_category is None:
        return False
    if event.event_type == NAMES[0]:
        with localcontext() as arithmetic:
            arithmetic.prec = 50
            return (props.unit_cost is not None and props.total_cost is not None
                    and props.currency == ('USD' if props.country == 'US' else 'GBP')
                    and props.unit_cost >= 0 and props.total_cost == props.quantity * props.unit_cost)
    if event.event_type == NAMES[1]:
        return props.department in DEPARTMENTS
    if event.event_type == NAMES[3]:
        return (props.lot_id is not None and props.expiry_date is not None and props.quantity > 0
                and 0 <= (props.expiry_date - event.timestamp.astimezone(UTC).date()).days <= 30)
    return True


def covered(intervals, start, end):
    cursor = start
    for interval in sorted(intervals, key=lambda item: item.start):
        left, right = interval.start.astimezone(UTC), interval.end.astimezone(UTC)
        if right <= cursor:
            continue
        if left > cursor:
            return False
        cursor = max(cursor, right)
        if cursor >= end:
            return True
    return False


async def read_manifest(factory, run_id):
    """Resolve a committed execution, including after an ambiguous acknowledgement."""
    try:
        async with factory() as session:
            row = await session.get(SourceClosureManifest, run_id)
            return row.result if row is not None else None
    except Exception:
        raise ClosureUnavailable('Source closure unavailable') from None


async def close_sources(factory, *, run_id: UUID, environment: str, country: str,
                        month_start: datetime, control: SyntheticClosureControl | None,
                        evaluated_at: datetime):
    """Caller supplies a unique execution ID; same ID resumes its stored snapshot.

    Explicit synthetic clock is used only for closed-period/backfill validation.
    Database transaction time records the actual snapshot. No production scope.
    """
    start, end = month_bounds(month_start)
    if environment not in ('development', 'test') or country not in ('US', 'UK') or evaluated_at.tzinfo is None:
        raise ValueError('Invalid synthetic closure scope')
    if control is not None and (control.environment != environment or control.country != country
                               or control.month_start.astimezone(UTC) != start):
        raise ValueError('Source control scope mismatch')
    existing = await read_manifest(factory, run_id)
    if existing is not None:
        if (existing['environment'], existing['country'], existing['period']['from']) != (environment, country, start.isoformat()):
            raise ValueError('Execution identity scope conflict')
        return existing
    try:
        result, snapshot = await _snapshot(factory, environment, country, start, end, control, evaluated_at)
        # A separate write never grants source writes or creates a publication.
        async with factory() as session, session.begin():
            await session.execute(insert(SourceClosureManifest).values(id=run_id, environment=environment,
                country=country, period_start=start, period_end=end, snapshot_at=snapshot,
                input_hash=result['input_hash'], status=result['status'], result=result)
                .on_conflict_do_nothing(index_elements=[SourceClosureManifest.id]))
        confirmed = await read_manifest(factory, run_id)
        if confirmed is None:
            raise ClosureUnavailable('Source closure unavailable')
        if (confirmed['environment'], confirmed['country'], confirmed['period']['from']) != (environment, country, start.isoformat()):
            raise ValueError('Execution identity scope conflict')
        return confirmed
    except Exception:
        raise ClosureUnavailable('Source closure unavailable') from None


@asynccontextmanager
async def _source_session(factory, existing=None):
    if existing is not None:
        yield existing  # Only the revision wrapper supplies its own RO/RR session.
    else:
        async with factory() as session, session.begin():
            await session.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
            yield session


async def _snapshot(factory, environment, country, start, end, control, now, *, extracted=None, calendar_policy=CALENDAR):
    if calendar_policy not in (CALENDAR, UTC_MONTHS):
        raise ValueError('UNKNOWN_SOURCE_CALENDAR_POLICY')
    if control is not None and control.revisions:
        if calendar_policy != CALENDAR:
            raise ValueError('SOURCE_REVISION_CALENDAR_UNAVAILABLE')
        from healthcore_business_performance.source_revisions import revision_snapshot
        return await revision_snapshot(factory, environment, country, start, end, control, now, extracted=extracted)
    return await _canonical_snapshot(factory, environment, country, start, end, control, now,
                                     extracted=extracted, calendar_policy=calendar_policy)


async def _canonical_snapshot(factory, environment, country, start, end, control, now, *, extracted=None, read_session=None,
                              calendar_policy=CALENDAR):
    """Optional internal output shares this exact read-only source snapshot."""
    if calendar_policy not in (CALENDAR, UTC_MONTHS):
        raise ValueError('UNKNOWN_SOURCE_CALENDAR_POLICY')
    reasons, inputs = set(), []
    counts = {name: dict(expected=0, captured=0, identical_duplicates=0, pending=0) for name in NAMES}
    now = now.astimezone(UTC)
    age = (now.year - start.year) * 12 + now.month - start.month
    if age < 1:
        reasons.add('PERIOD_NOT_CLOSED')
    elif age > 2 and (control is None or control.manual_backfill_digest is None):
        reasons.add('MANUAL_BACKFILL_REQUIRED')
    # Monthly manual reporting needs UTC month bounds, not holiday deadlines.
    # Existing source evaluators retain the ratified 2027 default unchanged.
    if calendar_policy == CALENDAR and start.year != 2027:
        reasons.add('CALENDAR_YEAR_UNAVAILABLE')
    clinics = {row.clinic_id: row for row in control.clinics} if control is not None else {}
    if not clinics:
        reasons.add('SOURCE_CONTROL_MISSING')
    for row in clinics.values():
        if not covered(row.intervals, start, end):
            reasons.add('COVERAGE_GAP')
    async with _source_session(factory, read_session) as session:
        snapshot = await session.scalar(select(func.transaction_timestamp()))
        catalogue = (await session.execute(select(Clinic.id, Jurisdiction.id).join(Jurisdiction,
            Jurisdiction.id == Clinic.jurisdiction_id).where(Jurisdiction.key == country, Clinic.is_active.is_(True)))).all()
        regional = {row[0]: row[1] for row in catalogue}
        if set(clinics) != set(regional):
            reasons.add('CATALOGUE_INCOMPLETE')
        inputs.append({'catalogue': sorted(str(value) for value in regional)})
        # Select only immutable supply fields; actor/reason are never loaded.
        field_names = ('id', 'item_id', 'clinic_id', 'lot_id', 'kind', 'delta', 'unit', 'occurred_at',
            'jurisdiction_id', 'jurisdiction_key', 'product_category', 'expiry_date',
            'unit_cost', 'total_cost', 'currency', 'department', 'vendor_id')
        fields = [getattr(InventoryMovement, name) for name in field_names]
        movement_rows = (await session.execute(select(*fields).join(Clinic, Clinic.id == InventoryMovement.clinic_id)
            .join(Jurisdiction, Jurisdiction.id == Clinic.jurisdiction_id)
            .where(or_(Jurisdiction.key == country, InventoryMovement.clinic_id.in_(clinics)),
                   InventoryMovement.result == 'accepted', InventoryMovement.kind.in_(('in', 'out')),
                   InventoryMovement.occurred_at >= start, InventoryMovement.occurred_at < end))).all()
        from types import SimpleNamespace
        expected = {}
        by_clinic = {key: [0, 0, 0, 0] for key in clinics}
        lot_products = dict((await session.execute(select(InventoryLot.id, InventoryLot.item_id)
            .join(InventoryMovement, InventoryMovement.lot_id == InventoryLot.id)
            .join(Clinic, Clinic.id == InventoryMovement.clinic_id).join(Jurisdiction, Jurisdiction.id == Clinic.jurisdiction_id)
            .where(or_(Jurisdiction.key == country, InventoryMovement.clinic_id.in_(clinics))).distinct())).all())

        def add_expected(event):
            key, value = semantic(event), normalized(event)
            if key in expected and expected[key] != value:
                reasons.add('SOURCE_IDENTITY_CONFLICT')
            expected[key] = value
            inputs.append({'source': value, 'event_id': str(event.eventId)})
            if event.properties.clinic_id not in clinics or event.properties.country != country:
                reasons.add('SOURCE_SCOPE_CONFLICT')
            if not quality(event):
                reasons.add('SOURCE_QUALITY_INVALID')
            if event.event_type == NAMES[3] and lot_products.get(event.properties.lot_id) != event.properties.product_id:
                reasons.add('EXPIRY_LOT_UNKNOWN')

        for row in movement_rows:
            inputs.append({'movement_hash': digest([str(value) if value is not None else None for value in row])})
            movement = SimpleNamespace(**dict(zip(field_names, row)))
            index = 0 if movement.kind == 'in' else 1
            counts[NAMES[index]]['expected'] += 1
            if movement.clinic_id in by_clinic:
                by_clinic[movement.clinic_id][index] += 1
            if regional.get(movement.clinic_id) != movement.jurisdiction_id:
                reasons.add('SOURCE_SCOPE_CONFLICT')
            try:
                add_expected(movement_event(movement, environment))
            except (ValidationError, ValueError):
                reasons.add('SOURCE_QUALITY_INVALID')
        transitions = (await session.execute(select(InventoryThresholdTransition, *fields)
            .join(InventoryMovement, InventoryMovement.id == InventoryThresholdTransition.movement_id)
            .join(Clinic, Clinic.id == InventoryMovement.clinic_id).join(Jurisdiction, Jurisdiction.id == Clinic.jurisdiction_id)
            .where(or_(Jurisdiction.key == country, InventoryMovement.clinic_id.in_(clinics)),
                   InventoryThresholdTransition.kind == 'activated', InventoryThresholdTransition.occurred_at >= start,
                   InventoryThresholdTransition.occurred_at < end))).all()
        for transition, *row in transitions:
            inputs.append({'transition_hash': digest([str(getattr(transition, field)) for field in
                ('id', 'episode_id', 'movement_id', 'kind', 'threshold', 'jurisdiction_id',
                 'jurisdiction_key', 'occurred_at', 'stock_quantity')])})
            movement = SimpleNamespace(**dict(zip(field_names, row)))
            if (NAMES[2], str(transition.episode_id)) not in expected:
                counts[NAMES[2]]['expected'] += 1
                if movement.clinic_id in by_clinic:
                    by_clinic[movement.clinic_id][2] += 1
            if (regional.get(movement.clinic_id) != transition.jurisdiction_id
                    or regional.get(movement.clinic_id) != movement.jurisdiction_id
                    or movement.jurisdiction_key != country):
                reasons.add('SOURCE_SCOPE_CONFLICT')
            try:
                add_expected(threshold_event(movement, transition, environment))
            except (ValidationError, ValueError):
                reasons.add('SOURCE_QUALITY_INVALID')
        # Outbox observation time is not the fact period. Use payload timestamp,
        # including delayed delivery, and conservatively block malformed payloads.
        outbox = (await session.execute(select(SupplyOutbox).where(SupplyOutbox.environment == environment,
            or_(SupplyOutbox.country == country, SupplyOutbox.payload['properties']['clinic_id'].astext.in_(
                [str(value) for value in clinics])), SupplyOutbox.event_type.in_(NAMES)))).scalars().all()
        for row in outbox:
            try:
                event = SUPPLY_MODELS[row.event_type].model_validate_json(json.dumps(row.payload))
            except (ValidationError, ValueError, TypeError):
                reasons.add('OUTBOX_PAYLOAD_INVALID')
                continue
            if not start <= event.timestamp.astimezone(UTC) < end:
                continue
            inputs.append({'outbox': normalized(event), 'delivered': row.delivered_at is not None,
                           'error': row.error_code is not None})
            if row.delivered_at is None or row.error_code is not None:
                counts[row.event_type]['pending'] += 1
                reasons.add('DELIVERY_PENDING')
            if row.event_type == NAMES[3]:
                if semantic(event) not in expected:
                    counts[NAMES[3]]['expected'] += 1
                    if event.properties.clinic_id in by_clinic:
                        by_clinic[event.properties.clinic_id][3] += 1
                add_expected(event)
            elif expected.get(semantic(event)) != normalized(event):
                reasons.add('OUTBOX_SOURCE_CONFLICT')
        for key, row in clinics.items():
            if tuple(by_clinic[key]) != row.expected:
                reasons.add('ACTIVITY_NOT_RECONCILED')
        # PostgreSQL projects only whitelisted fields from JSON. No raw message,
        # arbitrary tag, user or patient value is fetched into the evaluator.
        projections = []
        extras = []
        for name in NAMES:
            allowed = tuple(PROPERTIES[name].model_fields)
            projections.append((TelemetryRecord.event_type == name,
                func.jsonb_build_object(*[value for key in allowed for value in (key, TelemetryRecord.tags[key])])) )
            extras.append((TelemetryRecord.event_type == name,
                TelemetryRecord.tags.op('-')(cast(list(allowed) + ['eventId', 'schemaVersion'], ARRAY(Text))) == text("'{}'::jsonb")))
        records = (await session.execute(select(TelemetryRecord.id, TelemetryRecord.timestamp,
            TelemetryRecord.event_type, TelemetryRecord.tags['eventId'].astext,
            TelemetryRecord.tags['schemaVersion'].astext, case(*projections), case(*extras),
            TelemetryRecord.service, TelemetryRecord.level, TelemetryRecord.value.is_(None),
            TelemetryRecord.message.is_(None), TelemetryIngestion)
            .outerjoin(TelemetryIngestion, TelemetryIngestion.record_id == TelemetryRecord.id)
            .where(TelemetryRecord.timestamp >= start, TelemetryRecord.timestamp < end,
                TelemetryRecord.event_type.in_(NAMES), TelemetryRecord.tags['environment'].astext == environment,
                or_(TelemetryRecord.tags['country'].astext == country,
                    TelemetryRecord.tags['clinic_id'].astext.in_([str(value) for value in clinics]))))).all()
        found, identities, candidates = {}, {}, {}
        for row_id, at, name, identity, version, props, safe, service, level, no_value, no_message, receipt in records:
            try:
                event = SUPPLY_MODELS[name].model_validate_json(json.dumps(dict(eventId=identity,
                    timestamp=at.isoformat(), schemaVersion=version, event_type=name, properties=props)))
            except (ValidationError, ValueError, TypeError):
                reasons.add('CAPTURE_QUALITY_INVALID')
                continue
            value, key = normalized(event), semantic(event)
            if not safe or not quality(event) or service != 'api' or level != 'info' or not no_value or not no_message:
                reasons.add('CAPTURE_QUALITY_INVALID')
            if event.properties.country != country or event.properties.jurisdiction != country or event.properties.clinic_id not in clinics:
                reasons.add('CAPTURE_SCOPE_CONFLICT')
            signed = digest(value)
            if identity in identities and identities[identity] != signed:
                reasons.add('CAPTURE_IDENTITY_CONFLICT')
            identities[identity] = signed
            verified = (receipt is not None and receipt.event_id == event.eventId and receipt.received_at is not None
                        and receipt.content_hash == content_hash(map_event(event)))
            found.setdefault(key, []).append((value, verified))
            if extracted is not None:
                candidates.setdefault(key, []).append((not verified, str(row_id), event))
            inputs.append({'capture_hash': signed, 'event_id': identity, 'receipt_verified': verified,
                'receipt_hash': digest([str(receipt.event_id), str(receipt.record_id), receipt.content_hash,
                    str(receipt.received_at)]) if receipt is not None else None})
        for key, rows in found.items():
            name = key[0]
            signatures = {digest(value) for value, _ in rows}
            counts[name]['captured'] += 1
            counts[name]['identical_duplicates'] += len(rows) - len(signatures)
            if len(signatures) > 1:
                reasons.add('CAPTURE_IDENTITY_CONFLICT')
            if key not in expected:
                reasons.add('UNMATCHED_CAPTURE')
            elif any(value != expected[key] for value, _ in rows):
                reasons.add('CAPTURE_SOURCE_CONFLICT')
            if not any(verified for _, verified in rows):
                reasons.add('RECEIPT_UNVERIFIED')
        if set(expected) - set(found) or any(counts[name]['captured'] != counts[name]['expected'] for name in NAMES):
            reasons.add('CAPTURE_MISSING')
        if extracted is not None and not reasons:
            for key in sorted(candidates):
                _, row_id, event = min(candidates[key], key=lambda row: row[:2])
                extracted.append(dict(source_row_id=row_id, event_id=str(event.eventId),
                    semantic_key='|'.join(key), event_type=event.event_type,
                    event_time=event.timestamp.astimezone(UTC), clinic_id=event.properties.clinic_id,
                    country=country, month_start=start.date(), payload=normalized(event)))
    control_json = control.model_dump(mode='json') if control is not None else None
    identity = {'control': control_json, 'scope': [environment, country, start.isoformat()],
                'policy': POLICY_HASH, 'inputs': sorted(inputs, key=digest),
                'reasons': sorted(reasons), 'counts': counts}
    if calendar_policy != CALENDAR:
        identity['calendar'] = calendar_policy
    input_hash = digest(identity)
    return dict(status='Incomplete' if reasons else 'Complete', reasons=sorted(reasons),
        environment=environment, country=country, period={'from': start.isoformat(), 'to': end.isoformat()},
        snapshot_at=snapshot.isoformat(), input_hash=input_hash, sources=counts,
        contract_version='synthetic-source-closure-v1', policy_hash=POLICY_HASH, calendar_version=calendar_policy,
        evidence_digest=control.evidence_digest if control else None,
        catalogue_digest=control.catalogue_digest if control else None,
        expected_clinics=len(clinics), source_instance=str(control.instance_id) if control else None,
        scope='synthetic_snapshot_only', publication_created=False), snapshot
