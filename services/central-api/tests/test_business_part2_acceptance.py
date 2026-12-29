"""Final synthetic network, backlog, gap and cancelled-poll acceptance."""
import asyncio
from collections import Counter
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select

from app.inventory.models import InventoryItem, InventoryMovement
from app.main import app
from app.reference_data import seed
from app.reference_data.models import Clinic, Jurisdiction
from healthcore_business_performance import jobs
from healthcore_business_performance.extraction import extract_business_events, load_snapshot
from healthcore_business_performance.publication import read_month
from healthcore_business_performance.transformation import transform_business_metrics
from app.telemetry.supply_facts import movement_event
from app.telemetry.supply_outbox import put_event
from reporting_test_database import cleanup_reporting_database, fresh_reporting_database
from test_business_extraction_integration import deliver, params
from test_business_liveness import register
from test_business_publication_integration import publish
from test_business_reporting_api_integration import credentials
from test_business_source_revisions import raw_source

pytestmark = pytest.mark.integration


async def movements(factory, country, clinic, at, count=1, cost=Decimal('2')):
    async with factory() as session, session.begin():
        jurisdiction = await session.scalar(select(Jurisdiction.id).where(Jurisdiction.key == country))
        item = InventoryItem(title='Synthetic academic supply', product_code='SYN-PART2-'+uuid4().hex,
            unit='piece', uses_lots=False, product_category='ppe', created_by=uuid4())
        session.add(item)
        await session.flush()
        events = []
        for index in range(count):
            common = dict(item_id=item.id, clinic_id=clinic, unit='piece', pack_size=1,
                jurisdiction_id=jurisdiction, jurisdiction_key=country, actor_id=uuid4(),
                occurred_at=at, product_category='ppe')
            inbound = InventoryMovement(**common, kind='in', delta=10, previous_quantity=index*7,
                unit_cost=cost/10, total_cost=cost, currency='USD' if country=='US' else 'GBP')
            outbound = InventoryMovement(**common, kind='out', delta=-3, previous_quantity=index*7+10,
                department='general_consultation')
            session.add_all([inbound, outbound])
            await session.flush()
            for row in (inbound, outbound):
                event = movement_event(row, 'test')
                await put_event(session, event)
                events.append(event)
    return events


async def complete(factory, request):
    assert (await extract_business_events(factory, **request))['status'] == 'Extracted'
    await transform_business_metrics(factory, request['run_id'])
    return await publish(factory, request)


def daily(snapshot, event_type):
    return Counter(row['payload']['timestamp'][:10] for row in snapshot['inputs']
        if row['payload']['event_type'] == event_type)


def test_twelve_clinic_network_exact_report_and_source_read_only(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        month = datetime(2027,6,1,tzinfo=UTC)
        try:
            roster = {'US':[seed.US_CLINIC], 'UK':[seed.UK_CLINIC]}
            async with factory() as session, session.begin():
                at, actor = datetime.now(UTC), uuid4()
                for country, extra in [('US',8),('UK',2)]:
                    jurisdiction = await session.scalar(select(Jurisdiction.id).where(Jurisdiction.key==country))
                    for _ in range(extra):
                        row = Clinic(key='synthetic-network-'+uuid4().hex, label='Synthetic network clinic',
                            jurisdiction_id=jurisdiction, created_at=at, updated_at=at,
                            created_by=actor, updated_by=actor)
                        session.add(row)
                        await session.flush()
                        roster[country].append(row.id)
            requests = []
            for country in ('US','UK'):
                cost = Decimal('1.25') if country=='US' else Decimal('2.5')
                events = []
                for clinic in roster[country]:
                    events += await movements(factory,country,clinic,month.replace(day=10),cost=cost)
                await deliver(factory,events)
                request = params(country,month,(1,1,0,0))
                row = request['control'].clinics[0]
                request['control'] = request['control'].model_copy(update={'clinics':tuple(
                    row.model_copy(update={'clinic_id':clinic}) for clinic in roster[country])})
                requests.append(request)
            before = await raw_source(factory)
            for request in requests:
                marker = await complete(factory,request)
                assert marker['rows_loaded'] == len(roster[request['country']])
            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                response = await client.get('/reporting/monthly-clinic-supply-performance',
                    headers=await credentials(factory,'direction'))
            assert response.status_code==200,response.text
            value = response.json()
            assert value['month_start']=='2027-06-01' and len(value['clinics'])==12
            assert Counter(row['country'] for row in value['clinics'])=={'US':9,'UK':3}
            assert len({row['clinic_id'] for row in value['clinics']})==12
            for row in value['clinics']:
                assert Decimal(str(row['total_supply_cost']))==(Decimal('1.25') if row['country']=='US' else Decimal('2.5'))
                assert row['currency']==('USD' if row['country']=='US' else 'GBP')
                assert (row['supply_consumption_count'],row['critical_stockout_count'],row['expiry_risk_count'])==(1,0,0)
            assert await raw_source(factory)==before
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


def test_offline_burst_arrival_uses_fact_month_and_preserves_event_identity(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        months = [datetime(2027,1,1,tzinfo=UTC),datetime(2027,2,1,tzinfo=UTC)]
        try:
            requests, events = [], []
            for month,count in zip(months,[6,2]):
                events += await movements(factory,'US',seed.US_CLINIC,month.replace(day=10),count)
                request = params('US',month,(count,count,0,0))
                request['evaluated_at']=datetime(2027,3,1,tzinfo=UTC)
                request['control']=request['control'].model_copy(update={'manual_backfill_digest':'c'*64})
                requests.append(request)
                assert (await extract_business_events(factory,**request))['status']=='Incomplete'
            # One capture batch contains facts from both months; receipt order cannot partition them.
            await deliver(factory,list(reversed(events)))
            before = await raw_source(factory)
            for old,count in zip(requests,[6,2]):
                request=dict(old,run_id=uuid4())
                marker=await complete(factory,request)
                snapshot=await load_snapshot(factory,request['run_id'])
                assert daily(snapshot,'inbound_order_created')=={request['month_start'].replace(day=10).date().isoformat():count}
                assert {row['event_id'] for row in snapshot['inputs']}=={
                    str(event.eventId) for event in events if event.timestamp.month==request['month_start'].month}
                assert (await complete(factory,request))==marker
                report=await read_month(factory,country='US',month_start=request['month_start'].date())
                assert Decimal(report['rows'][0]['total_supply_cost'])==Decimal(2*count)
                assert report['rows'][0]['supply_consumption_count']==count
            assert await raw_source(factory)==before
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


def test_comparable_daily_drop_is_real_activity_but_missing_capture_blocks_month(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        month=datetime(2027,6,1,tzinfo=UTC)
        try:
            baseline=month.replace(day=7,hour=10)
            current=month.replace(day=14,hour=10)
            assert baseline.weekday()==current.weekday()
            events=await movements(factory,'US',seed.US_CLINIC,baseline,3)
            events+=await movements(factory,'US',seed.US_CLINIC,current,1)
            await deliver(factory,events)
            request=params('US',month,(4,4,0,0))
            marker=await complete(factory,request)
            profile=daily(await load_snapshot(factory,request['run_id']),'outbound_order_created')
            assert profile=={'2027-06-07':3,'2027-06-14':1}
            report=await read_month(factory,country='US',month_start=month.date())
            assert Decimal(report['rows'][0]['total_supply_cost'])==8
            assert report['rows'][0]['supply_consumption_count']==4  # No baseline extrapolation.
            delayed=await movements(factory,'US',seed.US_CLINIC,month.replace(day=21,hour=10))
            expected=request['control'].clinics[0].model_copy(update={'expected':(5,5,0,0)})
            pending=dict(request,run_id=uuid4(),control=request['control'].model_copy(update={'clinics':(expected,)}))
            blocked=await extract_business_events(factory,**pending)
            assert blocked['status']=='Incomplete' and 'DELIVERY_PENDING' in blocked['reasons']
            assert (await load_snapshot(factory,pending['run_id']))['inputs']==[]
            assert await read_month(factory,country='US',month_start=month.date())==report
            await deliver(factory,delayed)
            recovered=dict(pending,run_id=uuid4())
            assert (await complete(factory,recovered))['generation']==marker['generation']+1
            value=await read_month(factory,country='US',month_start=month.date())
            assert Decimal(value['rows'][0]['total_supply_cost'])==10
            assert value['rows'][0]['supply_consumption_count']==5
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


def test_cancelled_worker_poll_uses_existing_public_error_contract(monkeypatch):
    async def run():
        engine,factory=await fresh_reporting_database(monkeypatch)
        run_id=uuid4();started=asyncio.Event();task=None
        try:
            await register(factory,run_id)
            async def executor(_):
                started.set()
                await asyncio.Event().wait()
            task=asyncio.create_task(jobs.process_once(factory,'test',run_id=run_id,executor=executor))
            await asyncio.wait_for(started.wait(),5)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):await task
            async with factory() as session:
                assert (await session.get(jobs.ReportingRequest,run_id)).error_code=='WORKER_INTERRUPTED'
            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                response=await client.get('/reporting/pipeline-runs/'+str(run_id),headers=await credentials(factory))
            assert response.status_code==200,response.text
            assert response.json()['status']=='Pending'
            assert response.json()['error_code']=='STORAGE_UNAVAILABLE'
            assert response.json()['records_loaded']==0
        finally:
            if task is not None:
                task.cancel();await asyncio.gather(task,return_exceptions=True)
            await cleanup_reporting_database(engine)
    asyncio.run(run())
