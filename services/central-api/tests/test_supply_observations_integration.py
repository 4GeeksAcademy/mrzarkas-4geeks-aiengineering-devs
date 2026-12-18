"""Real synthetic observations: authorization, monthly identity and durable scan progress."""
import asyncio
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from sqlalchemy import select

from app.auth.dependencies import Actor
from app.auth.security import create_access_token
from app.inventory.models import InventoryItem, InventoryMovement
from app.reference_data import seed
from app.reference_data.models import Jurisdiction
from app.telemetry import supply_observations as observations, supply_outbox, storage
from app.telemetry.models import SupplyExpiryScan, TelemetryRecord
from app.telemetry.storage_schemas import ValidatedBatch
from app.telemetry.supply_facts import fact_event
from test_supply_outbox_integration import fixture, pending, make_due

pytestmark = pytest.mark.integration


async def set_date(client, item, days=10):
    admin={'Authorization':'Bearer '+create_access_token(uuid4(),'inventoryAdmin')}
    response=await client.patch('/inventory/items/'+item,json={
        'expiry_date':(datetime.now(UTC).date()+timedelta(days=days)).isoformat()},headers=admin)
    assert response.status_code==200


async def ready_scan(factory, settings, country):
    async with factory() as session, session.begin():
        state=await session.get(SupplyExpiryScan,(settings.app_environment,country))
        if state is not None:
            state.cursor=None
            state.next_scan_at=datetime.now(UTC)-timedelta(seconds=1)


async def legacy_date(factory, item, days=10):
    # Synthetic historical metadata that predates the new capture hook.
    async with factory() as session,session.begin():
        value=await session.get(InventoryItem,UUID(item))
        value.expiry_date=datetime.now(UTC).date()+timedelta(days=days)


async def scan_pass(factory,settings,country):
    for _ in range(20):
        await observations.scan_region(settings,country)
        async with factory() as session:
            if (await session.get(SupplyExpiryScan,(settings.app_environment,country))).cursor is None:
                return
    pytest.fail('Bounded scanner did not finish its pass')


async def deliver_item(factory,settings,country,item):
    for _ in range(20):
        await supply_outbox.publish_region(settings,country)
        if all(r.delivered_at is not None for r in await pending(factory,item)):
            return
    pytest.fail('Publisher did not deliver the expected item from its durable backlog')


@pytest.mark.parametrize('country',['US','UK'])
@pytest.mark.parametrize('kind',['in','out','adjust','configuration'])
def test_rejected_attempt_is_durable_scoped_and_never_retains_body(monkeypatch,country,kind):
    async def run():
        async with fixture(monkeypatch,country) as (client,factory,settings,manager,body):
            assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code==201
            route='/inventory/movements'
            rejected=dict(body,kind=kind,stock={'synthetic_value':'DO_NOT_RETAIN'})
            if kind=='configuration':
                route=f"/inventory/items/{body['item_id']}/clinics/{body['clinic_id']}/configuration"
                rejected=dict(reorder_point=3,stock={'synthetic_value':'DO_NOT_RETAIN'})
            response=await client.post(route,json=rejected,headers=manager)
            assert response.status_code==422
            rows=[r for r in await pending(factory,body['item_id']) if r.event_type=='direct_stock_edit_rejected']
            assert len(rows)==1 and rows[0].payload['properties']['quantity']==0
            assert rows[0].payload['properties']['country']==country
            assert 'DO_NOT_RETAIN' not in str(rows[0].payload)
            assert not {'actor_id','reason','stock','body'} & rows[0].payload['properties'].keys()
            outsider={'Authorization':'Bearer '+create_access_token(uuid4(),'inventoryManager',clinic_ids=())}
            assert (await client.post(route,json=rejected,headers=outsider)).status_code==422
            assert (await client.post(route,json=rejected)).status_code==401
            assert len([r for r in await pending(factory,body['item_id']) if r.event_type=='direct_stock_edit_rejected'])==1
            await deliver_item(factory,settings,country,body['item_id'])
            row=[r for r in await pending(factory,body['item_id']) if r.event_type=='direct_stock_edit_rejected'][0]
            assert row.delivered_at is not None
            async with factory() as session:
                values=(await session.scalars(select(InventoryMovement).where(InventoryMovement.item_id==UUID(body['item_id'])))).all()
                assert len(values)==1 and values[0].delta==10
    asyncio.run(run())


@pytest.mark.parametrize('source',['rejected','movement_expiry','read_expiry','scan','catalog_expiry'])
def test_observation_capture_failure_is_visible_and_atomic(monkeypatch,source):
    async def run():
        async with fixture(monkeypatch) as (client,factory,settings,manager,body):
            if source!='movement_expiry':
                assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code==201
            if source!='rejected':
                if source!='catalog_expiry':
                    await legacy_date(factory,body['item_id'])
                await ready_scan(factory,settings,'US')
            async with factory() as session:
                state=await session.get(SupplyExpiryScan,('test','US'))
                before_checkpoint=(state.cursor,state.next_scan_at,state.last_complete_at) if state else None
            with monkeypatch.context() as faulty:
                original=observations.put_event
                async def fail(*args):
                    await original(*args)
                    raise RuntimeError('Synthetic observation storage failure')
                faulty.setattr(observations,'put_event',fail)
                if source=='scan':
                    query=observations.expiry_query
                    def isolated(country,at,**kwargs):
                        return query(country,at,**kwargs).where(InventoryItem.id==UUID(body['item_id']))
                    faulty.setattr(observations,'expiry_query',isolated)
                    with pytest.raises(RuntimeError):
                        await observations.scan_region(settings,'US')
                elif source=='rejected':
                    response=await client.post('/inventory/movements',json=dict(body,stock=999),headers=manager)
                    assert response.status_code==503
                elif source=='read_expiry':
                    response=await client.get('/inventory/items/'+body['item_id']+'/stock',
                        params={'clinic_id':body['clinic_id']},headers=manager)
                    assert response.status_code==503
                elif source=='catalog_expiry':
                    admin={'Authorization':'Bearer '+create_access_token(uuid4(),'inventoryAdmin')}
                    response=await client.patch('/inventory/items/'+body['item_id'],json={
                        'expiry_date':(datetime.now(UTC).date()+timedelta(days=10)).isoformat()},headers=admin)
                    assert response.status_code==503
                else:
                    response=await client.post('/inventory/movements',json=body,headers=manager)
                    assert response.status_code==503
            rows=await pending(factory,body['item_id'])
            assert len(rows)==(0 if source=='movement_expiry' else 1)
            async with factory() as session:
                values=(await session.scalars(select(InventoryMovement).where(InventoryMovement.item_id==UUID(body['item_id'])))).all()
                assert len(values)==(0 if source=='movement_expiry' else 1)
                if source=='scan':
                    state=await session.get(SupplyExpiryScan,('test','US'))
                    after_checkpoint=(state.cursor,state.next_scan_at,state.last_complete_at) if state else None
                    assert after_checkpoint==before_checkpoint
                if source=='catalog_expiry':
                    assert (await session.get(InventoryItem,UUID(body['item_id']))).expiry_date is None
    asyncio.run(run())


@pytest.mark.parametrize('country',['US','UK'])
def test_expiry_without_stock_read_retries_and_preserves_monthly_first_flag(monkeypatch,country):
    async def run():
        async with fixture(monkeypatch,country) as (client,factory,settings,manager,body):
            assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code==201
            await legacy_date(factory,body['item_id'])
            await ready_scan(factory,settings,country)
            await scan_pass(factory,settings,country)
            rows=await pending(factory,body['item_id'])
            flag=next(r for r in rows if r.event_type=='supply_expiry_flagged')
            assert flag.payload['properties']['quantity']==10
            out=dict(body,kind='out',quantity=1,unit_cost=None,currency=None,department='chronic_care')
            assert (await client.post('/inventory/movements',json=out,headers=manager)).status_code==201
            await ready_scan(factory,settings,country)
            await asyncio.gather(observations.scan_region(settings,country),observations.scan_region(settings,country))
            await scan_pass(factory,settings,country)
            again=[r for r in await pending(factory,body['item_id']) if r.event_type=='supply_expiry_flagged']
            assert len(again)==1 and again[0].payload==flag.payload
            with monkeypatch.context() as faulty:
                async def fail(batch):raise storage.StorageUnavailable('Synthetic')
                faulty.setattr(supply_outbox,'store_batch',fail)
                await supply_outbox.publish_region(settings,country)
            await make_due(factory,[r.event_id for r in await pending(factory,body['item_id'])])
            await deliver_item(factory,settings.model_copy(deep=True),country,body['item_id'])
            assert all(r.delivered_at is not None for r in await pending(factory,body['item_id']))
    asyncio.run(run())


def test_scan_checkpoint_pages_resume_and_never_change_stock(monkeypatch):
    async def run():
        async with fixture(monkeypatch) as (client,factory,settings,manager,body):
            identifiers=[]
            async with factory() as session, session.begin():
                country=await session.scalar(select(Jurisdiction).where(Jurisdiction.key=='US'))
                for _ in range(105):
                    identity=uuid4();identifiers.append(identity)
                    session.add(InventoryItem(id=identity,title='Synthetic scanner item',product_code='SYN-SCAN-'+identity.hex,
                        unit='piece',uses_lots=False,pack_size=1,is_active=True,created_by=uuid4(),
                        product_category='ppe',expiry_date=datetime.now(UTC).date()+timedelta(days=10)))
                await session.flush()
                for identity in identifiers:
                    session.add(InventoryMovement(item_id=identity,clinic_id=seed.US_CLINIC,kind='in',delta=1,
                        unit='piece',pack_size=1,previous_quantity=0,result='accepted',actor_id=uuid4(),
                        jurisdiction_id=country.id,jurisdiction_key='US'))
            await ready_scan(factory,settings,'US')
            assert await observations.scan_region(settings,'US')==100
            async with factory() as session:
                checkpoint=await session.get(SupplyExpiryScan,('test','US'))
                assert checkpoint.cursor is not None
            for _ in range(10):
                await observations.scan_region(settings.model_copy(deep=True),'US')
                async with factory() as session:
                    if (await session.get(SupplyExpiryScan,('test','US'))).cursor is None:
                        break
            else:pytest.fail('Scanner did not complete its bounded pass')
            from app.telemetry.models import SupplyOutbox
            async with factory() as session:
                flags=(await session.scalars(select(SupplyOutbox).where(SupplyOutbox.event_type=='supply_expiry_flagged',
                    SupplyOutbox.payload['properties']['product_id'].astext.in_([str(v) for v in identifiers])))).all()
                assert len(flags)==105
                values=(await session.scalars(select(InventoryMovement).where(InventoryMovement.item_id.in_(identifiers)))).all()
                assert len(values)==105 and sum(v.delta for v in values)==105
                assert (await session.get(SupplyExpiryScan,('test','US'))).last_complete_at is not None
    asyncio.run(run())


def test_adopt_existing_first_monthly_flag_without_overwrite(monkeypatch):
    async def run():
        async with fixture(monkeypatch) as (client,factory,settings,manager,body):
            assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code==201
            await legacy_date(factory,body['item_id'])
            at=datetime.now(UTC)-timedelta(hours=1)
            fact=f"US|{body['clinic_id']}|{body['item_id']}|product|{at:%Y-%m}"
            event=fact_event('supply_expiry_flagged',fact,at,dict(jurisdiction='US',country='US',environment='test',
                clinic_id=UUID(body['clinic_id']),product_id=UUID(body['item_id']),product_category='ppe',quantity=7,
                unit='piece',expiry_date=datetime.now(UTC).date()+timedelta(days=10)))
            assert (await storage.store_batch(ValidatedBatch(1,(event,)))).stored==1
            await ready_scan(factory,settings,'US');await scan_pass(factory,settings,'US')
            flag=next(r for r in await pending(factory,body['item_id']) if r.event_type=='supply_expiry_flagged')
            assert flag.payload==event.model_dump(mode='json')
            await supply_outbox.publish_region(settings,'US')
            async with factory() as session:
                records=(await session.scalars(select(TelemetryRecord).where(TelemetryRecord.event_type=='supply_expiry_flagged',
                    TelemetryRecord.tags.contains({'product_id':body['item_id']})))).all()
                assert len(records)==1 and records[0].tags['quantity']==7
    asyncio.run(run())


@pytest.mark.parametrize('historic',['unknown','foreign','zero'])
def test_expiry_excludes_unknown_foreign_history_and_zero_stock(monkeypatch,historic):
    async def run():
        async with fixture(monkeypatch) as (client,factory,settings,manager,body):
            assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code==201
            if historic=='zero':
                out=dict(body,kind='out',quantity=10,unit_cost=None,currency=None,department='chronic_care')
                assert (await client.post('/inventory/movements',json=out,headers=manager)).status_code==201
            else:
                async with factory() as session, session.begin():
                    country=await session.scalar(select(Jurisdiction).where(Jurisdiction.key=='UK'))
                    session.add(InventoryMovement(item_id=UUID(body['item_id']),clinic_id=UUID(body['clinic_id']),
                        kind='in',delta=1,unit='piece',pack_size=1,previous_quantity=10,result='accepted',actor_id=uuid4(),
                        jurisdiction_id=country.id if historic=='foreign' else None,
                        jurisdiction_key='UK' if historic=='foreign' else None))
            await set_date(client,body['item_id'])
            await ready_scan(factory,settings,'US');await observations.scan_region(settings,'US')
            assert not [r for r in await pending(factory,body['item_id']) if r.event_type=='supply_expiry_flagged']
    asyncio.run(run())


def test_periodic_scanner_observes_expiry_after_date_change_without_stock_read(monkeypatch):
    async def run():
        async with fixture(monkeypatch) as (client,factory,settings,manager,body):
            assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code==201
            await legacy_date(factory,body['item_id'],days=31);await ready_scan(factory,settings,'US')
            scan=observations.scan_region
            async def aged(settings,country):
                return await scan(settings,country,at=datetime.now(UTC)+timedelta(days=1))
            monkeypatch.setattr(observations,'scan_region',aged)
            task=supply_outbox.start(None)
            try:
                for _ in range(165):
                    flags=[r for r in await pending(factory,body['item_id']) if r.event_type=='supply_expiry_flagged']
                    if flags and flags[0].delivered_at is not None:break
                    await asyncio.sleep(.1)
                else:pytest.fail('Periodic scanner did not capture and publish the unseen expiry')
            finally:
                await supply_outbox.stop(task)
    asyncio.run(run())
