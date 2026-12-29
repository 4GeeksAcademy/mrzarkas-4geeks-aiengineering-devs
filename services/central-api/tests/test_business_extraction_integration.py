"""PostgreSQL synthetic input staging, crash/retry and consistent extraction."""
import asyncio
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.inventory.models import InventoryItem, InventoryLot, InventoryMovement
from app.inventory.threshold_models import InventoryThresholdTransition
from app.reference_data import seed
from app.reference_data.models import Jurisdiction
from healthcore_business_performance.extraction import (ExtractionConflict, ExtractionUnavailable,
    compare_snapshots, extract_business_events, load_snapshot)
from app.reporting.models import PipelineRun, PipelineRunInput
from app.telemetry.mapping import map_event
from app.telemetry.models import SourceClosureManifest, SupplyOutbox, TelemetryIngestion, TelemetryRecord
from app.telemetry.repository import content_hash
from app.telemetry.storage import store_batch
from app.telemetry.storage_schemas import ValidatedBatch
from app.telemetry.supply_facts import fact_event, movement_event, threshold_event
from app.telemetry.supply_outbox import put_event
from test_source_closure_integration import control
from test_telemetry_storage_integration import connection

pytestmark = pytest.mark.integration


async def source(factory, region, month, *, delivered=True):
    clinic = seed.US_CLINIC if region == 'US' else seed.UK_CLINIC
    at = month.replace(day=10)
    async with factory() as session, session.begin():
        jurisdiction = await session.scalar(select(Jurisdiction.id).where(Jurisdiction.key == region))
        item = InventoryItem(title='Synthetic extraction supply', product_code='SYN-EXTRACT-' + uuid4().hex,
            unit='piece', uses_lots=True, product_category='ppe', created_by=uuid4())
        session.add(item)
        await session.flush()
        lot = InventoryLot(item_id=item.id, code='SYN-EXTRACT-' + uuid4().hex)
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
        events.append(fact_event('supply_expiry_flagged', uuid4(), at, dict(jurisdiction=region, country=region,
            environment='test', clinic_id=clinic, product_id=item.id, product_category='ppe', quantity=1,
            unit='piece', lot_id=lot.id, expiry_date=month.replace(day=20).date())))
        for event in events:
            await put_event(session, event)
    if delivered:
        await deliver(factory, events)
    return events


async def deliver(factory, events):
    assert (await store_batch(ValidatedBatch(len(events), tuple(events)))).stored == len(events)
    async with factory() as session, session.begin():
        for row in (await session.scalars(select(SupplyOutbox).where(
            SupplyOutbox.event_id.in_([event.eventId for event in events])))).all():
            row.delivered_at = datetime.now(UTC)


def params(region, month, expected=(1, 1, 1, 1)):
    next_month = month.replace(year=2028, month=1) if month.month == 12 else month.replace(month=month.month + 1)
    return dict(run_id=uuid4(), environment='test', country=region, month_start=month,
        control=control(region, month, expected), evaluated_at=next_month)


@pytest.mark.parametrize('region', ['US', 'UK'])
def test_durable_four_source_snapshot_concurrent_replay_and_comparison(monkeypatch, region):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        month = datetime(2027, 8, 1, tzinfo=UTC)
        request = params(region, month)
        try:
            events = await source(factory, region, month)
            async with factory() as session, session.begin():
                session.add(TelemetryRecord(**map_event(events[0])))
            first, retry = await asyncio.gather(extract_business_events(factory, **request),
                                                extract_business_events(factory, **request))
            assert first == retry and first['status'] == 'Extracted' and first['records_processed'] == 4
            assert first['publication_created'] is False
            snapshot = await load_snapshot(factory, request['run_id'])
            assert len(snapshot['inputs']) == 4
            inbound = next(row for row in snapshot['inputs'] if row['payload']['event_type'] == 'inbound_order_created')
            assert Decimal(inbound['payload']['properties']['total_cost']) == Decimal('21.25')
            assert all(not {'actor_id', 'reason', 'message', 'userId'} & row['payload'].keys() for row in snapshot['inputs'])
            await engine.dispose()
            assert (await load_snapshot(factory, request['run_id'])) == snapshot
            next_request = dict(request, run_id=uuid4())
            second = await extract_business_events(factory, **next_request)
            assert first['input_hash'] == second['input_hash']
            assert (await compare_snapshots(factory, request['run_id'], next_request['run_id']))['changed'] == 0
            with pytest.raises(ExtractionConflict):
                await extract_business_events(factory, **dict(request, control=request['control'].model_copy(
                    update={'evidence_digest': 'c' * 64})))
            async with factory() as session:
                assert await session.scalar(select(func.count()).select_from(PipelineRunInput).where(
                    PipelineRunInput.run_id == request['run_id'])) == 4
            # A new accepted source fact/capture adds one semantic input to a new
            # run, while the earlier committed checkpoint remains unchanged.
            async with factory() as session, session.begin():
                original = await session.get(InventoryMovement, events[0].properties.movement_id)
                extra = InventoryMovement(item_id=original.item_id, clinic_id=original.clinic_id,
                    lot_id=original.lot_id, kind='in', delta=1, unit='piece', pack_size=1, previous_quantity=1,
                    jurisdiction_id=original.jurisdiction_id, jurisdiction_key=region, actor_id=uuid4(),
                    occurred_at=month.replace(day=15), product_category='ppe', unit_cost=Decimal('1'),
                    total_cost=Decimal('1'), currency=original.currency)
                session.add(extra)
                await session.flush()
                added_event = movement_event(extra, 'test')
                await put_event(session, added_event)
            await deliver(factory, [added_event])
            updated = dict(request, run_id=uuid4(), control=request['control'].model_copy(update={
                'clinics': (request['control'].clinics[0].model_copy(update={'expected': (2, 1, 1, 1)}),)}))
            assert (await extract_business_events(factory, **updated))['records_processed'] == 5
            delta = await compare_snapshots(factory, request['run_id'], updated['run_id'])
            assert (delta['added'], delta['removed'], delta['changed']) == (1, 0, 0)
            assert delta['affected_periods'][0]['month_start'] == '2027-08-01'
            assert (await load_snapshot(factory, request['run_id'])) == snapshot
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_missing_coverage_and_pending_delivery_never_stage_ready_inputs(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        request = params('US', datetime(2027, 9, 1, tzinfo=UTC))
        try:
            events = await source(factory, 'US', request['month_start'], delivered=False)
            blocked = await extract_business_events(factory, **request)
            assert blocked['status'] == 'Incomplete' and blocked['records_processed'] == 0
            assert 'DELIVERY_PENDING' in blocked['reasons']
            assert (await load_snapshot(factory, request['run_id']))['inputs'] == []
            await deliver(factory, events)
            assert await extract_business_events(factory, **request) == blocked
            ready = await extract_business_events(factory, **dict(request, run_id=uuid4()))
            assert ready['status'] == 'Extracted' and ready['records_processed'] == 4
            no_control = await extract_business_events(factory, **dict(request, run_id=uuid4(), control=None))
            assert no_control['status'] == 'Incomplete' and 'SOURCE_CONTROL_MISSING' in no_control['reasons']
            with pytest.raises(ValueError, match='scope'):
                await extract_business_events(factory, **dict(request, country='UK'))
        finally:
            await engine.dispose()
    asyncio.run(run())


@pytest.mark.parametrize('fault', ['rollback', 'lost_ack'])
def test_staging_atomicity_and_committed_ack_recovery(monkeypatch, fault):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        month = datetime(2027, 10 if fault == 'rollback' else 11, 1, tzinfo=UTC)
        request = params('US', month)
        class FaultySession(AsyncSession):
            async def execute(self, statement, *args, **kwargs):
                result = await super().execute(statement, *args, **kwargs)
                if getattr(statement, 'is_insert', False) and statement.table.name == 'pipeline_run_inputs':
                    if fault == 'rollback':
                        raise RuntimeError('Synthetic secret staging failure before commit')
                    self.info['lose_ack'] = True
                return result

            @asynccontextmanager
            async def begin(self):
                async with super().begin() as transaction:
                    yield transaction
                if self.info.get('lose_ack'):
                    raise RuntimeError('Synthetic secret lost commit ACK')
        faulty = async_sessionmaker(engine, class_=FaultySession, expire_on_commit=False)
        try:
            await source(factory, 'US', month)
            with pytest.raises(ExtractionUnavailable) as error:
                await extract_business_events(faulty, **request)
            assert str(error.value) == 'Extraction unavailable'
            snapshot = await load_snapshot(factory, request['run_id'])
            if fault == 'rollback':
                assert snapshot is None
                from uuid import NAMESPACE_URL, uuid5
                from healthcore_business_performance.extraction import VERSION
                manifest_id = uuid5(NAMESPACE_URL, f'healthcore|{VERSION}|{request["run_id"]}')
                async with factory() as session:
                    assert await session.get(SourceClosureManifest, manifest_id) is None
            else:
                assert snapshot is not None and len(snapshot['inputs']) == 4
            ready = await extract_business_events(factory, **request)
            assert ready['status'] == 'Extracted' and ready['records_processed'] == 4
            assert await extract_business_events(factory, **request) == ready
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_manifest_and_inputs_share_repeatable_read_snapshot(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        month = datetime(2027, 12, 1, tzinfo=UTC)
        request = params('UK', month, (0, 0, 0, 0))
        injected = False
        class ConcurrentSession(AsyncSession):
            async def execute(self, statement, *args, **kwargs):
                nonlocal injected
                if not injected and 'FROM reference_clinic' in str(statement):
                    injected = True
                    await source(factory, 'UK', month)
                return await super().execute(statement, *args, **kwargs)
        concurrent = async_sessionmaker(engine, class_=ConcurrentSession, expire_on_commit=False)
        try:
            first = await extract_business_events(concurrent, **request)
            assert injected and first['status'] == 'Extracted' and first['records_processed'] == 0
            assert (await load_snapshot(factory, request['run_id']))['inputs'] == []
            changed_control = request['control'].model_copy(update={
                'clinics': (request['control'].clinics[0].model_copy(update={'expected': (1, 1, 1, 1)}),)})
            second = await extract_business_events(factory, **dict(request, run_id=uuid4(), control=changed_control))
            assert second['status'] == 'Extracted' and second['records_processed'] == 4
            assert first['snapshot_hash'] != second['snapshot_hash']
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_corrupted_input_cannot_resume_as_extracted(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        request = params('UK', datetime(2027, 9, 1, tzinfo=UTC))
        try:
            await source(factory, 'UK', request['month_start'])
            assert (await extract_business_events(factory, **request))['status'] == 'Extracted'
            async with factory() as session, session.begin():
                row = await session.scalar(select(PipelineRunInput).where(PipelineRunInput.run_id == request['run_id']))
                row.content_hash = '0' * 64  # explicitly corrupt disposable QA staging, never business source
            with pytest.raises(ExtractionUnavailable, match='Extraction unavailable'):
                await load_snapshot(factory, request['run_id'])
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_snapshot_comparison_detects_cost_change_and_move_between_months():
    """Business golden cases of verified snapshots, without source UPDATE/DELETE."""
    from copy import deepcopy
    from healthcore_business_performance.extraction import snapshot_difference
    from app.telemetry.source_closure import digest
    clinic, instance = str(seed.UK_CLINIC), str(uuid4())
    def snapshot(month, cost):
        payload = dict(event_type='inbound_order_created', timestamp=month+'-10T00:00:00+00:00',
            properties=dict(clinic_id=clinic, country='UK', total_cost=cost))
        return dict(reference=dict(status='Extracted', environment='test', country='UK',
            source_control=dict(instance_id=instance)), inputs=[dict(semantic_key='inbound|synthetic-movement',
                payload=payload, content_hash=digest(payload))])
    original, revised = snapshot('2027-10', '21.25'), snapshot('2027-10', '30')
    change = snapshot_difference(original, revised)
    assert (change['added'], change['removed'], change['changed']) == (0, 0, 1)
    moved = snapshot('2027-11', '30')
    shifted = snapshot_difference(revised, moved)
    assert shifted['changed'] == 1
    assert {row['month_start'] for row in shifted['affected_periods']} == {'2027-10-01', '2027-11-01'}
    empty = deepcopy(revised)
    empty['inputs'] = []
    removed = snapshot_difference(revised, empty)
    assert (removed['added'], removed['removed'], removed['changed']) == (0, 1, 0)
    assert removed['publication_created'] is False
    invalid = deepcopy(revised)
    invalid['reference']['status'] = 'Incomplete'
    with pytest.raises(ExtractionConflict):
        snapshot_difference(original, invalid)
    cross_region = deepcopy(revised)
    cross_region['reference']['country'] = 'US'
    with pytest.raises(ExtractionConflict):
        snapshot_difference(original, cross_region)
