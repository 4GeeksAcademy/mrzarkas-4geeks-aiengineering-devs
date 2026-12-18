"""Read-only synthetic source reconciliation; no endpoint, repair or ETL."""
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy import select, text
from sqlalchemy.orm import load_only

from app.inventory.models import InventoryMovement
from app.inventory.threshold_models import InventoryThresholdTransition
from app.reference_data.models import Clinic, Jurisdiction
from app.telemetry.models import SupplyOutbox, TelemetryIngestion, TelemetryRecord


def equal(actual, expected):
    if isinstance(expected, Decimal):
        try:
            return Decimal(str(actual)) == expected
        except (InvalidOperation, ValueError):
            return False
    return actual == (str(expected) if expected is not None and not isinstance(expected, (str, int)) else expected)


async def source_coverage(session, start: datetime, end: datetime, *, environment: str, country: str):
    """Use a fresh session; return counts only, within one regional DB snapshot.

    Missing legacy metadata is reported separately from absent captures. Registered
    durable observations are measured by outbox creation time. Their historical
    denominator cannot be reconstructed: even clean current reconciliation does
    not establish retrospective or monthly completeness for all five sources.
    """
    if (environment not in {'development', 'test'} or country not in {'US', 'UK'}
            or start.tzinfo is None or end.tzinfo is None or start >= end):
        raise ValueError('Invalid synthetic source coverage scope')
    start, end = start.astimezone(UTC), end.astimezone(UTC)
    names = ('inbound_order_created', 'outbound_order_created', 'stock_threshold_triggered')
    counters = {name: dict(expected=0, captured=0, missing=0, duplicates=0,
                          mismatched=0, incomplete_source=0, missing_receipt=0) for name in names}
    async with session.begin():
        await session.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
        region_id = await session.scalar(select(Jurisdiction.id).where(Jurisdiction.key == country))
        fields = tuple(getattr(InventoryMovement, name) for name in (
            'id', 'clinic_id', 'item_id', 'lot_id', 'kind', 'delta', 'unit', 'occurred_at',
            'jurisdiction_id', 'jurisdiction_key', 'product_category', 'expiry_date',
            'unit_cost', 'total_cost', 'currency', 'department', 'vendor_id'))
        movements = (await session.scalars(select(InventoryMovement).options(load_only(*fields)).join(Clinic,
            Clinic.id == InventoryMovement.clinic_id).join(Jurisdiction, Jurisdiction.id == Clinic.jurisdiction_id)
            .where(Jurisdiction.key == country, InventoryMovement.occurred_at >= start,
                   InventoryMovement.occurred_at < end, InventoryMovement.result == 'accepted',
                   InventoryMovement.kind.in_(('in', 'out'))))).all()
        transitions = (await session.execute(select(InventoryThresholdTransition, InventoryMovement)
            .options(load_only(*fields))
            .join(InventoryMovement, InventoryMovement.id == InventoryThresholdTransition.movement_id)
            .join(Clinic, Clinic.id == InventoryMovement.clinic_id)
            .join(Jurisdiction, Jurisdiction.id == Clinic.jurisdiction_id)
            .where(Jurisdiction.key == country, InventoryThresholdTransition.kind == 'activated',
                   InventoryThresholdTransition.occurred_at >= start,
                   InventoryThresholdTransition.occurred_at < end))).all()
        records = (await session.execute(select(TelemetryRecord, TelemetryIngestion)
            .outerjoin(TelemetryIngestion, TelemetryIngestion.record_id == TelemetryRecord.id)
            .where(TelemetryRecord.event_type.in_(names), TelemetryRecord.timestamp >= start,
                   TelemetryRecord.timestamp < end,
                   TelemetryRecord.tags['environment'].astext == environment,
                   TelemetryRecord.tags['country'].astext == country))).all()
        indexed = {}
        for record, receipt in records:
            key = record.tags.get('episode_id' if record.event_type == names[2] else 'movement_id')
            indexed.setdefault((record.event_type, key), []).append((record, receipt))

        def reconcile(name, key, at, expected, required, valid_region):
            expected.update(jurisdiction=country, schemaVersion='1.4.0')
            count = counters[name]
            count['expected'] += 1
            count['incomplete_source'] += int(any(expected.get(field) is None for field in required)
                or expected['country'] != country or not valid_region)
            found = indexed.pop((name, str(key)), [])
            if not found:
                count['missing'] += 1
                return
            count['captured'] += 1
            count['duplicates'] += max(0, len(found) - 1)
            count['missing_receipt'] += int(any(ledger is None or ledger.received_at is None
                or str(ledger.event_id) != record.tags.get('eventId') for record, ledger in found))
            count['mismatched'] += int(any(record.timestamp != at or
                any(not equal(record.tags.get(field), value) for field, value in expected.items())
                for record, _ in found))

        for value in movements:
            expected = dict(clinic_id=value.clinic_id, country=value.jurisdiction_key,
                product_id=value.item_id, product_category=value.product_category,
                quantity=abs(value.delta), unit=value.unit, lot_id=value.lot_id, expiry_date=value.expiry_date)
            if value.kind == 'in':
                expected.update(unit_cost=value.unit_cost, total_cost=value.total_cost, currency=value.currency,
                                vendor_id=value.vendor_id)
                required = ('product_category', 'unit_cost', 'total_cost', 'currency')
                name = names[0]
            else:
                expected['department'] = value.department
                required, name = ('product_category', 'department'), names[1]
            reconcile(name, value.id, value.occurred_at, expected, required, value.jurisdiction_id == region_id)
        for transition, movement in transitions:
            expected = dict(clinic_id=movement.clinic_id, country=transition.jurisdiction_key,
                product_id=movement.item_id, product_category=movement.product_category,
                quantity=transition.stock_quantity, reorder_point=transition.threshold, unit=movement.unit)
            reconcile(names[2], transition.episode_id, transition.occurred_at, expected,
                      ('product_category', 'quantity'), transition.jurisdiction_id == region_id
                      and movement.jurisdiction_id == region_id and movement.jurisdiction_key == country)
        for name in names:
            counters[name]['unmatched_captures'] = sum(len(rows) for (kind, _), rows in indexed.items() if kind == name)
            counters[name]['status'] = ('GAPS' if any(counters[name][field] for field in
                ('missing', 'duplicates', 'mismatched', 'incomplete_source', 'missing_receipt', 'unmatched_captures'))
                else 'RECONCILED_IN_WINDOW' if counters[name]['expected'] else 'NO_SOURCE_FACTS')
        observed = {name: dict(expected=0, pending=0, delivered=0, captured=0, mismatched=0) for name in
                    ('direct_stock_edit_rejected', 'supply_expiry_flagged')}
        sources = (await session.execute(select(SupplyOutbox, TelemetryRecord)
            .outerjoin(TelemetryIngestion, TelemetryIngestion.event_id == SupplyOutbox.event_id)
            .outerjoin(TelemetryRecord, TelemetryRecord.id == TelemetryIngestion.record_id)
            .where(SupplyOutbox.event_type.in_(observed), SupplyOutbox.environment == environment,
                   SupplyOutbox.country == country, SupplyOutbox.created_at >= start,
                   SupplyOutbox.created_at < end))).all()
        for source, record in sources:
            count = observed[source.event_type]
            count['expected'] += 1
            count['pending' if source.delivered_at is None else 'delivered'] += 1
            if record is not None:
                count['captured'] += 1
                count['mismatched'] += int(record.timestamp != datetime.fromisoformat(source.payload['timestamp'])
                    or any(not equal(record.tags.get(field), value) for field, value in source.payload['properties'].items()))
    return dict(period={'from': start.isoformat(), 'to': end.isoformat()}, environment=environment, country=country,
                sources=counters, completeness='UNPROVEN',
                durable_observations=observed,
                unmeasurable_sources=['direct_stock_edit_rejected', 'supply_expiry_flagged'])
