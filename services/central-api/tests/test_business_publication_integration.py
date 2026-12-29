"""Synthetic PostgreSQL publication, leases, stale writers and commit recovery."""
import asyncio
from contextlib import asynccontextmanager
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid4, uuid5

import pytest
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.inventory.models import InventoryMovement
from healthcore_business_performance.extraction import extract_business_events
from app.reporting.models import (MonthlyClinicSupplyPerformance as Monthly, MonthlyPublicationState as State,
    PipelineWindowLock as Window)
from healthcore_business_performance.publication import (PublicationConflict, PublicationUnavailable, StaleLease, WindowBusy,
    acquire_window, publish_business_metrics, read_month, read_publication, release_window, renew_window)
from healthcore_business_performance.transformation import transform_business_metrics
from app.telemetry.supply_facts import movement_event
from app.telemetry.supply_outbox import put_event
from test_business_extraction_integration import deliver, params, source
from test_telemetry_storage_integration import connection

pytestmark = pytest.mark.integration


async def prepared(factory, region, month):
    start = datetime(2027, month, 1, tzinfo=UTC)
    end = start.replace(year=2028, month=1) if month == 12 else start.replace(month=month+1)
    async with factory() as session:
        # Explicit isolated-fixture inventory denominator. Never infer coverage
        # from captures or apply this test control to actual operation.
        rows = (await session.execute(select(InventoryMovement.kind, func.count(), func.sum(InventoryMovement.total_cost))
            .where(InventoryMovement.jurisdiction_key == region, InventoryMovement.occurred_at >= start,
                InventoryMovement.occurred_at < end).group_by(InventoryMovement.kind))).all()
    if not rows:
        await source(factory, region, start)
        inbound, outbound, cost = 1, 1, Decimal('21.25')
    else:
        values = {row[0]: row for row in rows}
        inbound, outbound, cost = values['in'][1], values['out'][1], values['in'][2]
    request = params(region, start, (inbound, outbound, 1, 1))
    request['control'] = request['control'].model_copy(update={
        'instance_id': uuid5(NAMESPACE_URL, f'synthetic-publication|{region}|{month}')})
    assert (await extract_business_events(factory, **request))['status'] == 'Extracted'
    assert (await transform_business_metrics(factory, request['run_id']))['status'] == 'Transformed'
    return request, cost


async def repack(factory, request):
    request = dict(request, run_id=uuid4())
    assert (await extract_business_events(factory, **request))['status'] == 'Extracted'
    await transform_business_metrics(factory, request['run_id'])
    return request


async def publish(factory, request, **kwargs):
    return await publish_business_metrics(factory, request['run_id'], evaluated_at=request['evaluated_at'], **kwargs)


@pytest.mark.parametrize('region', ['US','UK'])
def test_atomic_monthly_publication_retry_uuid_and_exact_currency(monkeypatch, region):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            request, cost = await prepared(factory, region, 8)
            previous = await read_month(factory,country=region,month_start=request['month_start'].date())
            first = await publish(factory,request)
            assert first['status'] == 'Completed' and first['publication_created'] is True
            assert first['generation'] == (previous['publication']['generation'] if previous else 0)+1
            assert await publish(factory,request) == first
            monthly = await read_month(factory,country=region,month_start=request['month_start'].date())
            assert len(monthly['rows']) == first['rows_loaded'] == 1
            assert Decimal(monthly['rows'][0]['total_supply_cost']) == cost
            assert monthly['rows'][0]['currency'] == ('USD' if region == 'US' else 'GBP')
            async with factory() as session:
                old_id = await session.scalar(select(Monthly.id).where(Monthly.country == region,
                    Monthly.month_start == request['month_start'].date()))
            newer = await repack(factory,request)
            second = await publish(factory,newer)
            assert second['generation'] == first['generation']+1 and second['parent_run_id'] == str(request['run_id'])
            async with factory() as session:
                assert await session.scalar(select(Monthly.id).where(Monthly.country == region,
                    Monthly.month_start == request['month_start'].date())) == old_id
            await engine.dispose()
            assert await read_publication(factory,request['run_id']) == first  # historical confirmation survives revision
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_one_window_owner_and_expiry_fencing_reject_old_worker(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            first, _ = await prepared(factory,'US',9)
            second = await repack(factory,first)
            lease = await acquire_window(factory,first['run_id'])
            with pytest.raises(WindowBusy): await acquire_window(factory,second['run_id'])
            renewed = await renew_window(factory,lease)
            assert renewed.fencing_token == lease.fencing_token and renewed.expires_at > lease.expires_at
            async with factory() as session, session.begin():
                await session.execute(update(Window).where(Window.source_instance == lease.source_instance,
                    Window.country == lease.country, Window.month_start == lease.month_start)
                    .values(expires_at=func.clock_timestamp()-timedelta(seconds=1)))
            new_lease = await acquire_window(factory,second['run_id'])
            assert new_lease.fencing_token > lease.fencing_token
            with pytest.raises(StaleLease): await publish(factory,first,lease=lease)
            with pytest.raises(StaleLease): await renew_window(factory,lease)
            with pytest.raises(StaleLease): await release_window(factory,lease)
            completed = await publish(factory,second,lease=new_lease)
            assert completed['status'] == 'Completed'
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_same_run_concurrent_publication_has_one_generation(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            request, _ = await prepared(factory,'UK',9)
            lease = await acquire_window(factory,request['run_id'])
            first, second = await asyncio.gather(publish(factory,request,lease=lease),publish(factory,request,lease=lease))
            assert first == second
            latest = await read_month(factory,country='UK',month_start=request['month_start'].date())
            assert latest['publication']['generation'] == first['generation']
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_source_change_blocks_old_snapshot_and_new_revision_replaces_values(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            baseline, cost = await prepared(factory,'US',10)
            await publish(factory,baseline)
            old = await repack(factory,baseline)
            before = await read_month(factory,country='US',month_start=baseline['month_start'].date())
            async with factory() as session, session.begin():
                original = await session.scalar(select(InventoryMovement).where(InventoryMovement.kind == 'in',
                    InventoryMovement.jurisdiction_key == 'US', InventoryMovement.occurred_at >= baseline['month_start'],
                    InventoryMovement.occurred_at < baseline['evaluated_at']))
                extra = InventoryMovement(item_id=original.item_id, clinic_id=original.clinic_id, lot_id=original.lot_id,
                    kind='in',delta=1,unit=original.unit,pack_size=1,previous_quantity=1,
                    jurisdiction_id=original.jurisdiction_id,jurisdiction_key='US',actor_id=uuid4(),
                    occurred_at=baseline['month_start'].replace(day=15),product_category='ppe',
                    unit_cost=Decimal('1'),total_cost=Decimal('1'),currency='USD')
                session.add(extra); await session.flush()
                event = movement_event(extra,'test'); await put_event(session,event)
            await deliver(factory,[event])
            lease = await acquire_window(factory,old['run_id'])
            with pytest.raises(PublicationConflict,match='SNAPSHOT_CHANGED'): await publish(factory,old,lease=lease)
            assert await read_month(factory,country='US',month_start=baseline['month_start'].date()) == before
            await release_window(factory,lease)
            changed_control = baseline['control'].model_copy(update={'clinics':(
                baseline['control'].clinics[0].model_copy(update={'expected':(baseline['control'].clinics[0].expected[0]+1,1,1,1)}),)})
            newer = await repack(factory,dict(baseline,control=changed_control))
            await publish(factory,newer)
            after = await read_month(factory,country='US',month_start=baseline['month_start'].date())
            assert Decimal(after['rows'][0]['total_supply_cost']) == cost+1
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_older_snapshot_cannot_overwrite_later_publication(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            older, _ = await prepared(factory,'UK',10)
            later = await repack(factory,older)
            completed = await publish(factory,later)
            lease = await acquire_window(factory,older['run_id'])
            with pytest.raises(PublicationConflict,match='STALE_SNAPSHOT'): await publish(factory,older,lease=lease)
            assert (await read_month(factory,country='UK',month_start=older['month_start'].date()))['publication'] == completed
            await release_window(factory,lease)
        finally:
            await engine.dispose()
    asyncio.run(run())


@pytest.mark.parametrize('fault',['rollback','lost_ack','expiry'])
def test_publication_faults_preserve_atomic_state_and_recover_ack(monkeypatch,fault):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        region, month = ('US',11) if fault=='rollback' else ('UK',11) if fault=='lost_ack' else ('UK',12)
        class FaultySession(AsyncSession):
            async def execute(self,statement,*args,**kwargs):
                result = await super().execute(statement,*args,**kwargs)
                if getattr(statement,'is_insert',False) and statement.table.name == 'monthly_clinic_supply_performance':
                    if fault=='rollback': raise RuntimeError('Synthetic private publication fault')
                    if fault=='expiry': await asyncio.sleep(1.1)
                    if fault=='lost_ack': self.info['lost_ack']=True
                return result
            @asynccontextmanager
            async def begin(self):
                async with super().begin() as transaction: yield transaction
                if self.info.get('lost_ack'): raise RuntimeError('Synthetic private lost commit ACK')
        faulty = async_sessionmaker(engine,class_=FaultySession,expire_on_commit=False)
        try:
            request, _ = await prepared(factory,region,month)
            before = await read_month(factory,country=region,month_start=request['month_start'].date())
            lease = await acquire_window(factory,request['run_id'],lease_seconds=1 if fault=='expiry' else 120)
            with pytest.raises(StaleLease if fault=='expiry' else PublicationUnavailable):
                await publish(faulty,request,lease=lease)
            committed = await read_publication(factory,request['run_id'])
            if fault=='lost_ack':
                assert committed is not None and await publish(factory,request,lease=lease) == committed
            else:
                assert committed is None
                assert await read_month(factory,country=region,month_start=request['month_start'].date()) == before
                if fault=='expiry': lease = await acquire_window(factory,request['run_id'])
                assert (await publish(factory,request,lease=lease))['status']=='Completed'
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_scope_binding_and_forged_lease_cannot_cross_namespace(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            request, _ = await prepared(factory,'UK',12)
            await publish(factory,request)
            before = await read_month(factory,country='UK',month_start=request['month_start'].date())
            changed = await repack(factory,dict(request,control=request['control'].model_copy(update={'instance_id':uuid4()})))
            lease = await acquire_window(factory,changed['run_id'])
            with pytest.raises(StaleLease): await publish(factory,changed,lease=replace(lease,environment='development'))
            with pytest.raises(PublicationConflict,match='PUBLICATION_SCOPE_CONFLICT'): await publish(factory,changed,lease=lease)
            assert await read_month(factory,country='UK',month_start=request['month_start'].date()) == before
            await release_window(factory,lease)
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_catalogue_state_conflict_rejects_without_deleting_rows(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            request, _ = await prepared(factory,'US',11)
            await publish(factory,request)
            before = await read_month(factory,country='US',month_start=request['month_start'].date())
            newer = await repack(factory,request)
            async with factory() as session, session.begin():
                state = await session.get(State,('US',request['month_start'].date()))
                original = list(state.clinic_ids); state.clinic_ids=[str(uuid4())]  # only disposable metadata QA
            lease = await acquire_window(factory,newer['run_id'])
            with pytest.raises(PublicationConflict,match='CATALOGUE_CHANGED'): await publish(factory,newer,lease=lease)
            async with factory() as session, session.begin():
                state = await session.get(State,('US',request['month_start'].date())); state.clinic_ids=original
            assert await read_month(factory,country='US',month_start=request['month_start'].date()) == before
            await release_window(factory,lease)
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_incomplete_checkpoint_never_publishes_or_changes_last_valid_month(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            request, _ = await prepared(factory,'UK',10)
            await publish(factory,request)
            before = await read_month(factory,country='UK',month_start=request['month_start'].date())
            blocked = dict(request,run_id=uuid4(),control=None)
            assert (await extract_business_events(factory,**blocked))['status'] == 'Incomplete'
            with pytest.raises(PublicationConflict,match='OUTPUT_NOT_READY'): await publish(factory,blocked)
            assert await read_publication(factory,blocked['run_id']) is None
            assert await read_month(factory,country='UK',month_start=request['month_start'].date()) == before
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_reader_pins_one_generation_during_concurrent_publication(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        injected = False
        try:
            request, _ = await prepared(factory,'UK',9)
            previous = await publish(factory,request)
            newer = await repack(factory,request)
            class ObservedSession(AsyncSession):
                async def get(self,entity,*args,**kwargs):
                    nonlocal injected
                    result = await super().get(entity,*args,**kwargs)
                    if entity is State and not injected:
                        injected = True
                        await publish(factory,newer)
                    return result
            observed = async_sessionmaker(engine,class_=ObservedSession,expire_on_commit=False)
            pinned = await read_month(observed,country='UK',month_start=request['month_start'].date())
            assert injected and pinned['publication'] == previous
            assert (await read_month(factory,country='UK',month_start=request['month_start'].date()))['publication']['run_id'] == str(newer['run_id'])
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_corrupted_destination_does_not_return_a_valid_pack(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            request, _ = await prepared(factory,'US',11)
            await publish(factory,request)
            before = await read_month(factory,country='US',month_start=request['month_start'].date())
            async with factory() as session, session.begin():
                row = await session.scalar(select(Monthly).where(Monthly.country=='US',Monthly.month_start==request['month_start'].date()))
                saved_cost = row.total_supply_cost; row.total_supply_cost += 1  # disposable destination QA only
            with pytest.raises(PublicationUnavailable,match='Publication unavailable'):
                await read_month(factory,country='US',month_start=request['month_start'].date())
            async with factory() as session, session.begin():
                row = await session.scalar(select(Monthly).where(Monthly.country=='US',Monthly.month_start==request['month_start'].date()))
                row.total_supply_cost = saved_cost
            assert await read_month(factory,country='US',month_start=request['month_start'].date()) == before
        finally:
            await engine.dispose()
    asyncio.run(run())
