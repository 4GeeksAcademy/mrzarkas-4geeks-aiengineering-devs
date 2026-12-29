"""Literal 1412/847 retry and trusted multi-month replay, on fresh synthetic DBs."""
import asyncio
from contextlib import asynccontextmanager
from copy import deepcopy
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.inventory.models import InventoryItem, InventoryMovement
from app.reference_data import seed
from app.reference_data.models import Jurisdiction
from healthcore_business_performance import backfill
from healthcore_business_performance.backfill import changed_months, plan_months, reprocess_months
from healthcore_business_performance.extraction import ExtractionConflict, ExtractionUnavailable, extract_business_events, load_snapshot
from app.reporting.models import MonthlyClinicSupplyPerformance as Monthly, PipelineRunInput
from healthcore_business_performance.publication import read_month, read_publication
from healthcore_business_performance.transformation import load_output, transform_business_metrics
from app.telemetry.models import SupplyOutbox
from app.telemetry.supply_facts import movement_event
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_extraction_integration import deliver, params
from test_business_publication_integration import publish
from test_source_closure_integration import control


@pytest.mark.integration
@pytest.mark.parametrize('fault', ['rollback', 'lost_ack'])
def test_1412_keys_847_partial_staging_retry_equals_clean_publication(monkeypatch, fault):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        request = params('US', datetime(2027, 10, 1, tzinfo=UTC), (1412, 0, 0, 0))
        try:
            async with factory() as session, session.begin():
                jurisdiction = await session.scalar(select(Jurisdiction.id).where(Jurisdiction.key == 'US'))
                item = InventoryItem(title='Synthetic retry supply', product_code='SYN-RETRY-' + uuid4().hex,
                    unit='piece', uses_lots=False, product_category='ppe', created_by=uuid4())
                session.add(item)
                await session.flush()
                movements = [InventoryMovement(item_id=item.id, clinic_id=seed.US_CLINIC, kind='in',
                    delta=1, previous_quantity=index, unit='piece', pack_size=1,
                    jurisdiction_id=jurisdiction, jurisdiction_key='US', actor_id=uuid4(),
                    occurred_at=request['month_start'].replace(day=10), product_category='ppe',
                    unit_cost=Decimal('0.01'), total_cost=Decimal('0.01'), currency='USD') for index in range(1412)]
                session.add_all(movements)
                await session.flush()
                events = [movement_event(movement, 'test') for movement in movements]
                at = datetime.now(UTC)
                await session.execute(insert(SupplyOutbox).values([dict(event_id=event.eventId,
                    environment='test', country='US', event_type=event.event_type,
                    payload=event.model_dump(mode='json'), created_at=at, next_attempt_at=at, attempts=0)
                    for event in events]))
            await deliver(factory, events)
            observed = []

            class FaultySession(AsyncSession):
                async def execute(self, statement, *args, **kwargs):
                    if getattr(statement, 'is_insert', False) and statement.table.name == 'pipeline_run_inputs':
                        values = list(statement._multi_values[0])  # Test-only split of the real SQL insert.
                        assert len(values) == 1412
                        await super().execute(insert(PipelineRunInput).values(values[:847]))
                        observed.append(await super().scalar(select(func.count()).select_from(PipelineRunInput)
                            .where(PipelineRunInput.run_id == request['run_id'])))
                        if fault == 'rollback':
                            raise RuntimeError('Synthetic staging failure after 847 keys')
                        self.info['lost_ack'] = True
                        return await super().execute(insert(PipelineRunInput).values(values[847:]))
                    return await super().execute(statement, *args, **kwargs)

                @asynccontextmanager
                async def begin(self):
                    async with super().begin() as transaction:
                        yield transaction
                    if self.info.get('lost_ack'):
                        raise RuntimeError('Synthetic lost commit acknowledgement')

            faulty = async_sessionmaker(engine, class_=FaultySession, expire_on_commit=False)
            with pytest.raises(ExtractionUnavailable):
                await extract_business_events(faulty, **request)
            assert observed == [847]
            snapshot = await load_snapshot(factory, request['run_id'])
            assert (snapshot is None) == (fault == 'rollback')
            assert await read_publication(factory, request['run_id']) is None
            assert await read_month(factory, country='US', month_start=request['month_start'].date()) is None
            recovered = await extract_business_events(factory, **request)
            assert recovered['status'] == 'Extracted' and recovered['records_processed'] == 1412
            assert await extract_business_events(factory, **request) == recovered
            async with factory() as session:
                keys = (await session.scalars(select(PipelineRunInput.semantic_key)
                    .where(PipelineRunInput.run_id == request['run_id']))).all()
            assert len(keys) == len(set(keys)) == 1412
            await transform_business_metrics(factory, request['run_id'])
            first = await publish(factory, request)
            assert first['status'] == 'Completed' and first['rows_loaded'] == 1
            assert await publish(factory, request) == first
            clean = dict(request, run_id=uuid4())
            await extract_business_events(factory, **clean)
            await transform_business_metrics(factory, clean['run_id'])
            assert (await load_output(factory, clean['run_id']))['reference']['output_hash'] == first['output_hash']
            async with factory() as session:
                original_id = await session.scalar(select(Monthly.id))
            second = await publish(factory, clean)
            assert second['generation'] == first['generation'] + 1
            report = await read_month(factory, country='US', month_start=request['month_start'].date())
            assert len(report['rows']) == 1 and Decimal(report['rows'][0]['total_supply_cost']) == Decimal('14.12')
            async with factory() as session:
                assert await session.scalar(select(Monthly.id)) == original_id
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
def test_multi_month_backfill_resumes_without_duplicate_generations(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        starts, instance, batch = (date(2027, 2, 1), date(2027, 3, 1)), uuid4(), uuid4()
        controls = {start: control('UK', datetime(start.year, start.month, 1, tzinfo=UTC)).model_copy(
            update={'instance_id': instance, 'manual_backfill_digest': 'c' * 64}) for start in starts}
        args = dict(batch_id=batch, environment='test', country='UK', month_starts=starts,
                    controls=controls, evaluated_at=datetime(2027, 7, 1, tzinfo=UTC))
        try:
            first = await reprocess_months(factory, **args)
            assert first['status'] == 'Completed' and len(first['months']) == 2
            assert await reprocess_months(factory, **args) == first
            for row in first['months']:
                report = await read_month(factory, country='UK', month_start=date.fromisoformat(row['month_start']))
                assert report['publication']['generation'] == 1 and report['rows'][0]['total_supply_cost'] == '0'
            # Already confirmed months remain recoverable after worker restart.
            await engine.dispose()
            assert await reprocess_months(factory, **args) == first
            changed = dict(controls)
            changed[starts[0]] = changed[starts[0]].model_copy(update={'evidence_digest': 'd' * 64})
            rejected = await reprocess_months(factory, **dict(args, controls=changed))
            assert rejected['status'] == 'Incomplete' and rejected['months'][0]['status'] == 'Incomplete'
            assert rejected['months'][1] == first['months'][1]
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
def test_missing_month_control_never_claims_completed_batch_or_publishes_zero(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        february, march = date(2027, 2, 1), date(2027, 3, 1)
        approved = control('US', datetime(2027, 2, 1, tzinfo=UTC)).model_copy(update={'manual_backfill_digest': 'c' * 64})
        try:
            result = await reprocess_months(factory, batch_id=uuid4(), environment='test', country='US',
                month_starts=(february, march), controls={february: approved}, evaluated_at=datetime(2027, 7, 1, tzinfo=UTC))
            assert result['status'] == 'Incomplete'
            assert [row['status'] for row in result['months']] == ['Completed', 'Incomplete']
            assert await read_month(factory, country='US', month_start=march) is None
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


def test_changed_month_plan_keeps_old_new_and_removed_partitions_without_mutating_inputs():
    instance = str(uuid4())
    def snapshot(month, cost):
        return dict(reference=dict(status='Extracted', environment='test', country='UK',
            source_control=dict(instance_id=instance)), inputs=[dict(semantic_key='synthetic-movement',
            content_hash=cost, payload=dict(timestamp=month + '-10T00:00:00+00:00',
                properties=dict(clinic_id=str(seed.UK_CLINIC), country='UK')))])
    before, after = snapshot('2027-02', 'old'), snapshot('2027-03', 'new')
    preserved = deepcopy((before, after))
    assert changed_months(before, after) == (date(2027, 2, 1), date(2027, 3, 1))
    assert (before, after) == preserved
    removed = deepcopy(after)
    removed['inputs'] = []
    assert changed_months(before, removed) == (date(2027, 2, 1),)
    foreign = deepcopy(after)
    foreign['reference']['country'] = 'US'
    with pytest.raises(ExtractionConflict):
        changed_months(before, foreign)


def test_backfill_plan_is_stable_deduplicated_and_rejects_unsupported_scope():
    batch, starts = uuid4(), (date(2027, 3, 1), date(2027, 2, 1))
    plan = plan_months(batch, 'test', 'US', starts)
    assert plan == plan_months(batch, 'test', 'US', starts + starts)
    assert plan != plan_months(batch, 'test', 'UK', starts)
    for environment, country, months in [('production', 'US', starts), ('test', 'GB', starts),
                                         ('test', 'US', (date(2026, 1, 1),)), ('test', 'US', ())]:
        with pytest.raises(ValueError):
            plan_months(batch, environment, country, months)


def test_changed_snapshot_backfill_rejects_foreign_source_before_writes(monkeypatch):
    instance, before_id, after_id = str(uuid4()), uuid4(), uuid4()
    reference = dict(status='Extracted', environment='test', country='UK',
                     source_control=dict(instance_id=instance))
    def snapshot(month, content):
        return dict(reference=reference, inputs=[dict(semantic_key='synthetic-movement', content_hash=content,
            payload=dict(timestamp=month+'-10T00:00:00+00:00',
                         properties=dict(clinic_id=str(seed.UK_CLINIC), country='UK')))])
    async def load(factory, run_id):
        return snapshot('2027-02', 'old') if run_id == before_id else snapshot('2027-03', 'new')
    async def forbidden(*args, **kwargs):
        raise AssertionError('Foreign source must be rejected before processing')
    monkeypatch.setattr(backfill, 'load_snapshot', load)
    monkeypatch.setattr(backfill, 'reprocess_months', forbidden)
    foreign = control('UK', datetime(2027, 2, 1, tzinfo=UTC)).model_copy(update={'manual_backfill_digest': 'c'*64})
    async def run():
        with pytest.raises(ExtractionConflict, match='source instance conflict'):
            await backfill.reprocess_changed_snapshots(None, before_run_id=before_id, after_run_id=after_id,
                batch_id=uuid4(), environment='test', country='UK', controls={date(2027, 2, 1): foreign},
                evaluated_at=datetime(2027, 7, 1, tzinfo=UTC))
    asyncio.run(run())
