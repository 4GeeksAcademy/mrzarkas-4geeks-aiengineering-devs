"""Real PostgreSQL closure with explicit synthetic controls; no real attestations."""
import asyncio
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.inventory.models import InventoryItem, InventoryLot, InventoryMovement
from app.inventory.threshold_models import InventoryThresholdTransition
from app.reference_data import seed
from app.reference_data.models import Jurisdiction
from app.telemetry.mapping import map_event
from app.telemetry.models import SourceClosureManifest, SupplyOutbox, TelemetryIngestion, TelemetryRecord
from app.telemetry.source_closure import (ClinicControl, CoverageInterval, SyntheticClosureControl,
    ClosureUnavailable, close_sources, covered, month_bounds, read_manifest)
from app.telemetry.storage import store_batch
from app.telemetry.storage_schemas import ValidatedBatch
from app.telemetry.supply_facts import fact_event, movement_event, threshold_event
from app.telemetry.supply_outbox import put_event
from test_telemetry_storage_integration import connection

pytestmark = pytest.mark.integration


def control(region, month, expected=(0, 0, 0, 0)):
    start, end = month_bounds(month)
    return SyntheticClosureControl(instance_id=uuid4(), environment='test', country=region,
        month_start=start, catalogue_digest='a' * 64, evidence_digest='b' * 64,
        clinics=(ClinicControl(clinic_id=seed.US_CLINIC if region == 'US' else seed.UK_CLINIC,
            intervals=(CoverageInterval(start=start, end=end),), expected=expected),))


@pytest.mark.parametrize('region', ['US', 'UK'])
def test_closed_zero_activity_coverage_backfill_and_durable_identity(monkeypatch, region):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        month, now = datetime(2027, 2, 1, tzinfo=UTC), datetime(2027, 3, 1, tzinfo=UTC)
        approved = control(region, month)
        async def close(evidence=approved, *, at=now, run_id=None):
            return await close_sources(factory, run_id=run_id or uuid4(), environment='test', country=region,
                month_start=month, control=evidence, evaluated_at=at)
        try:
            absent = await close(None)
            assert absent['status'] == 'Incomplete' and 'SOURCE_CONTROL_MISSING' in absent['reasons']
            run_id = uuid4()
            complete = await close(run_id=run_id)
            assert complete['status'] == 'Complete' and complete['reasons'] == []
            assert complete['publication_created'] is False
            assert all(row['expected'] == row['captured'] == 0 for row in complete['sources'].values())
            # Resume retrieves confirmed DB state; changed inputs never overwrite it.
            assert await close(None, run_id=run_id) == complete
            assert await read_manifest(factory, run_id) == complete
            await engine.dispose()  # No live pooled connection or in-memory cache is needed.
            assert await read_manifest(factory, run_id) == complete
            gapped = approved.model_copy(update={'clinics': (approved.clinics[0].model_copy(update={
                'intervals': (CoverageInterval(start=month, end=datetime(2027, 2, 20, tzinfo=UTC)),)}),)})
            assert 'COVERAGE_GAP' in (await close(gapped))['reasons']
            lost = approved.model_copy(update={'clinics': (approved.clinics[0].model_copy(update={'expected': (1, 0, 0, 0)}),)})
            assert 'ACTIVITY_NOT_RECONCILED' in (await close(lost))['reasons']
            assert 'PERIOD_NOT_CLOSED' in (await close(at=month))['reasons']
            assert 'MANUAL_BACKFILL_REQUIRED' in (await close(at=datetime(2027, 5, 1, tzinfo=UTC)))['reasons']
            manual = approved.model_copy(update={'manual_backfill_digest': 'c' * 64})
            assert (await close(manual, at=datetime(2027, 5, 1, tzinfo=UTC)))['status'] == 'Complete'
            async with factory() as session:
                assert await session.get(SourceClosureManifest, run_id) is not None
            with pytest.raises(ValueError, match='scope'):
                await close_sources(factory, run_id=run_id, environment='test', country='UK' if region == 'US' else 'US',
                    month_start=month, control=None, evaluated_at=now)
        finally:
            await engine.dispose()
    asyncio.run(run())


@pytest.mark.parametrize('region', ['US', 'UK'])
def test_four_sources_missing_pending_late_duplicate_conflict_and_quality(monkeypatch, region):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        month, at, now = datetime(2027, 1, 1, tzinfo=UTC), datetime(2027, 1, 10, tzinfo=UTC), datetime(2027, 3, 1, tzinfo=UTC)
        clinic = seed.US_CLINIC if region == 'US' else seed.UK_CLINIC
        approved = control(region, month, (1, 1, 1, 1))
        async def close(evidence=approved):
            return await close_sources(factory, run_id=uuid4(), environment='test', country=region,
                month_start=month, control=evidence, evaluated_at=now)
        try:
            async with factory() as session, session.begin():
                jurisdiction = await session.scalar(select(Jurisdiction.id).where(Jurisdiction.key == region))
                item = InventoryItem(title='Synthetic closure supplies', product_code='SYN-CLOSE-' + uuid4().hex,
                    unit='piece', uses_lots=True, product_category='ppe', created_by=uuid4())
                session.add(item)
                await session.flush()
                lot = InventoryLot(item_id=item.id, code='SYN-CLOSE-' + uuid4().hex)
                session.add(lot)
                await session.flush()
                common = dict(item_id=item.id, clinic_id=clinic, lot_id=lot.id, unit='piece', pack_size=1,
                    jurisdiction_id=jurisdiction, jurisdiction_key=region, actor_id=uuid4(), occurred_at=at, product_category='ppe')
                inbound = InventoryMovement(**common, kind='in', delta=10, previous_quantity=0,
                    unit_cost=Decimal('2.125'), total_cost=Decimal('21.25'), currency='USD' if region == 'US' else 'GBP')
                outbound = InventoryMovement(**common, kind='out', delta=-9, previous_quantity=10, department='chronic_care')
                session.add_all([inbound, outbound])
                await session.flush()
                transition = InventoryThresholdTransition(episode_id=uuid4(), movement_id=outbound.id,
                    kind='activated', threshold=3, jurisdiction_id=jurisdiction, jurisdiction_key=region, occurred_at=at, stock_quantity=1)
                session.add(transition)
                await session.flush()
                events = [movement_event(inbound, 'test'), movement_event(outbound, 'test'), threshold_event(outbound, transition, 'test')]
                props = dict(jurisdiction=region, country=region, environment='test', clinic_id=clinic,
                    product_id=item.id, product_category='ppe', quantity=1, unit='piece', lot_id=lot.id,
                    expiry_date=datetime(2027, 1, 20).date())
                events.append(fact_event('supply_expiry_flagged', uuid4(), at, props))
                for event in events:
                    await put_event(session, event)
            missing = await close()
            assert missing['status'] == 'Incomplete' and 'CAPTURE_MISSING' in missing['reasons']
            assert 'DELIVERY_PENDING' in missing['reasons']
            assert [row['expected'] for row in missing['sources'].values()] == [1, 1, 1, 1]
            # Explicit synthetic receipt clock in March; event month stays January.
            # Neither the host clock nor the application's domain clock changes.
            from app.telemetry import storage
            class ReceiptClock(datetime):
                @classmethod
                def now(cls, tz=None):
                    return now
            with monkeypatch.context() as late:
                late.setattr(storage, 'datetime', ReceiptClock)
                result = await store_batch(ValidatedBatch(4, tuple(events)))
            assert result.stored == 4
            async with factory() as session:
                receipts = (await session.scalars(select(TelemetryIngestion).where(
                    TelemetryIngestion.event_id.in_([event.eventId for event in events])))).all()
                assert len(receipts) == 4 and all(row.received_at == now for row in receipts)
            pending = await close()
            assert 'CAPTURE_MISSING' not in pending['reasons'] and 'DELIVERY_PENDING' in pending['reasons']
            async with factory() as session, session.begin():
                rows = (await session.scalars(select(SupplyOutbox).where(SupplyOutbox.event_id.in_([event.eventId for event in events])))).all()
                for row in rows:
                    row.delivered_at = datetime.now(UTC)
            complete = await close()
            assert complete['status'] == 'Complete', complete['reasons']
            assert complete['sources']['outbound_order_created']['captured'] == 1  # nine units, one event
            async with factory() as session, session.begin():
                session.add(TelemetryRecord(**map_event(events[0])))  # identical historical copy, no second receipt
            duplicate = await close()
            assert duplicate['status'] == 'Complete'
            assert duplicate['sources']['inbound_order_created']['identical_duplicates'] == 1
            conflict = events[0].model_copy(update={'eventId': uuid4(), 'properties': events[0].properties.model_copy(
                update={'quantity': 999, 'currency': 'GBP' if region == 'US' else 'USD'})})
            assert (await store_batch(ValidatedBatch(1, (conflict,)))).stored == 1
            broken = await close()
            assert broken['status'] == 'Incomplete'
            assert {'CAPTURE_IDENTITY_CONFLICT', 'CAPTURE_SOURCE_CONFLICT', 'CAPTURE_QUALITY_INVALID'} <= set(broken['reasons'])
            # New incomplete generations leave every earlier confirmed snapshot intact.
            assert await read_manifest(factory, uuid4()) is None
            async with factory() as session:
                records = (await session.scalars(select(SourceClosureManifest).where(
                    SourceClosureManifest.input_hash == complete['input_hash']))).all()
                assert len(records) == 1 and records[0].status == 'Complete'
            assert not {'actor_id', 'reason', 'message', 'patient', 'payload'} & broken.keys()
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_scope_calendar_and_safe_failure(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            params = dict(run_id=uuid4(), environment='production', country='US',
                month_start=datetime(2027, 1, 1, tzinfo=UTC), control=None, evaluated_at=datetime(2027, 2, 1, tzinfo=UTC))
            with pytest.raises(ValueError, match='synthetic'):
                await close_sources(factory, **params)
            params.update(environment='test', month_start=datetime(2026, 1, 1, tzinfo=UTC))
            result = await close_sources(factory, **params)
            assert 'CALENDAR_YEAR_UNAVAILABLE' in result['reasons']
            class Unavailable:
                def __call__(self):
                    raise RuntimeError('Synthetic secret database failure')
            with pytest.raises(ClosureUnavailable) as error:
                await read_manifest(Unavailable(), uuid4())
            assert str(error.value) == 'Source closure unavailable'
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_coverage_holes_and_month_contract():
    start, end = month_bounds(datetime(2027, 1, 1, tzinfo=UTC))
    middle = datetime(2027, 1, 15, tzinfo=UTC)
    assert covered((CoverageInterval(start=start, end=middle), CoverageInterval(start=middle, end=end)), start, end)
    assert not covered((), start, end)
    with pytest.raises(ValueError):
        month_bounds(start.replace(tzinfo=None))
    with pytest.raises(ValueError):
        month_bounds(start.replace(hour=1))
    with pytest.raises(ValueError):
        control('US', start).model_copy().model_validate(dict(control('US', start).model_dump(), departments=('unknown',)))


def test_read_only_repeatable_snapshot_excludes_concurrent_capture(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        month = datetime(2027, 6, 1, tzinfo=UTC)
        approved = control('US', month)
        props = dict(jurisdiction='US', country='US', environment='test', clinic_id=seed.US_CLINIC,
            product_id=uuid4(), product_category='ppe', quantity=1, unit='piece', movement_id=uuid4(),
            unit_cost=Decimal('1'), total_cost=Decimal('1'), currency='USD', vendor_id=None)
        event = fact_event('inbound_order_created', uuid4(), datetime(2027, 6, 10, tzinfo=UTC), props)
        injected = False
        statements = []
        class ObservedSession(AsyncSession):
            async def execute(self, statement, *args, **kwargs):
                nonlocal injected
                statements.append(str(statement))
                if not injected and 'FROM reference_clinic' in str(statement):
                    injected = True
                    assert (await store_batch(ValidatedBatch(1, (event,)))).stored == 1
                return await super().execute(statement, *args, **kwargs)
        observed = async_sessionmaker(engine, class_=ObservedSession, expire_on_commit=False)
        try:
            first = await close_sources(observed, run_id=uuid4(), environment='test', country='US',
                month_start=month, control=approved, evaluated_at=datetime(2027, 7, 1, tzinfo=UTC))
            assert injected and first['status'] == 'Complete'
            second = await close_sources(factory, run_id=uuid4(), environment='test', country='US',
                month_start=month, control=approved, evaluated_at=datetime(2027, 7, 1, tzinfo=UTC))
            assert second['status'] == 'Incomplete' and 'UNMATCHED_CAPTURE' in second['reasons']
            assert any('REPEATABLE READ, READ ONLY' in value for value in statements)
            assert all(not value.startswith(('UPDATE inventory', 'INSERT INTO inventory', 'UPDATE telemetry_events'))
                       for value in statements)
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_missing_metadata_unknown_receipt_and_expiry_lot_block_closure(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        month, at = datetime(2027, 4, 1, tzinfo=UTC), datetime(2027, 4, 10, tzinfo=UTC)
        approved = control('US', month, (1, 1, 1, 1))
        try:
            async with factory() as session, session.begin():
                region = await session.scalar(select(Jurisdiction.id).where(Jurisdiction.key == 'US'))
                item = InventoryItem(title='Synthetic incomplete source', product_code='SYN-NULL-' + uuid4().hex,
                    unit='piece', created_by=uuid4())
                session.add(item)
                await session.flush()
                common = dict(item_id=item.id, clinic_id=seed.US_CLINIC, unit='piece', pack_size=1,
                    jurisdiction_id=region, jurisdiction_key='US', actor_id=uuid4(), occurred_at=at, product_category='ppe')
                inbound = InventoryMovement(**common, kind='in', delta=10, previous_quantity=0)  # no cost/currency
                outbound = InventoryMovement(**common, kind='out', delta=-9, previous_quantity=10)  # no department
                session.add_all([inbound, outbound])
                await session.flush()
                transition = InventoryThresholdTransition(episode_id=uuid4(), movement_id=outbound.id,
                    kind='activated', threshold=3, jurisdiction_id=region, jurisdiction_key='US', occurred_at=at, stock_quantity=1)
                session.add(transition)
                await session.flush()
                events = [movement_event(inbound, 'test'), movement_event(outbound, 'test'), threshold_event(outbound, transition, 'test')]
                props = dict(jurisdiction='US', country='US', environment='test', clinic_id=seed.US_CLINIC,
                    product_id=item.id, product_category='ppe', quantity=1, unit='piece', lot_id=None,
                    expiry_date=datetime(2027, 4, 20).date())
                events.append(fact_event('supply_expiry_flagged', uuid4(), at, props))
                for event in events:
                    await put_event(session, event)
                    session.add(TelemetryRecord(**map_event(event)))  # historical capture, unknown receipt
                # Invalid episode is retained as malformed evidence, not coerced or ignored.
                malformed = map_event(events[2])
                malformed['tags'] = dict(malformed['tags'], episode_id=None, eventId=str(uuid4()))
                session.add(TelemetryRecord(**malformed))
            result = await close_sources(factory, run_id=uuid4(), environment='test', country='US',
                month_start=month, control=approved, evaluated_at=datetime(2027, 5, 1, tzinfo=UTC))
            assert result['status'] == 'Incomplete'
            assert {'SOURCE_QUALITY_INVALID', 'CAPTURE_QUALITY_INVALID', 'EXPIRY_LOT_UNKNOWN',
                    'RECEIPT_UNVERIFIED'} <= set(result['reasons'])
            assert result['sources']['inbound_order_created']['expected'] == 1
            assert result['sources']['outbound_order_created']['expected'] == 1
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_committed_manifest_survives_lost_acknowledgement(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        run_id, month = uuid4(), datetime(2027, 7, 1, tzinfo=UTC)
        class LostAckSession(AsyncSession):
            async def execute(self, statement, *args, **kwargs):
                if getattr(statement, 'is_insert', False) and statement.table.name == 'telemetry_source_closure':
                    self.info['lose_ack'] = True
                return await super().execute(statement, *args, **kwargs)

            @asynccontextmanager
            async def begin(self):
                async with super().begin() as transaction:
                    yield transaction
                if self.info.get('lose_ack'):
                    raise RuntimeError('Synthetic lost acknowledgement after real commit')
        faulty = async_sessionmaker(engine, class_=LostAckSession, expire_on_commit=False)
        params = dict(run_id=run_id, environment='test', country='US', month_start=month,
            control=control('US', month), evaluated_at=datetime(2027, 8, 1, tzinfo=UTC))
        try:
            with pytest.raises(ClosureUnavailable, match='Source closure unavailable'):
                await close_sources(faulty, **params)
            confirmed = await read_manifest(factory, run_id)
            assert confirmed is not None and confirmed['status'] == 'Complete'
            assert await close_sources(factory, **params) == confirmed
            async with factory() as session:
                rows = (await session.scalars(select(SourceClosureManifest).where(SourceClosureManifest.id == run_id))).all()
                assert len(rows) == 1 and rows[0].result == confirmed
        finally:
            await engine.dispose()
    asyncio.run(run())
