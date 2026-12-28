"""Durable publication with real synthetic PostgreSQL transactions and HTTP."""
import asyncio
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from fastapi import HTTPException
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select, text

from app.auth.security import create_access_token
from app.db.session import get_session
from app.inventory.models import InventoryMovement
from app.main import app
from app.reference_data import seed
from app.telemetry import incident_producer, supply_outbox, storage
from app.telemetry.models import SupplyOutbox, TelemetryIngestion, TelemetryRecord
from app.telemetry.storage_schemas import ValidatedBatch
from app.telemetry.supply_schemas import SUPPLY_MODELS
from test_telemetry_storage_integration import connection

pytestmark = pytest.mark.integration


@asynccontextmanager
async def fixture(monkeypatch, region='US'):
    engine, factory, settings = connection(monkeypatch)
    monkeypatch.setattr(incident_producer, '_producer', None)
    async def sessions():
        async with factory() as session:
            yield session
    app.dependency_overrides[get_session] = sessions
    clinic = seed.US_CLINIC if region == 'US' else seed.UK_CLINIC
    actor = uuid4()
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
            catalog = {'Authorization': 'Bearer ' + create_access_token(actor, 'inventoryAdmin')}
            manager = {'Authorization': 'Bearer ' + create_access_token(actor, 'inventoryManager', clinic_ids=(clinic,))}
            item = (await client.post('/inventory/items', json={'title':'Synthetic durable supply',
                'product_code':'SYN-OUTBOX-'+uuid4().hex,'unit':'piece','product_category':'ppe'}, headers=catalog)).json()['id']
            assert (await client.post(f'/inventory/items/{item}/clinics/{clinic}/configuration',
                json={'reorder_point':3},headers=manager)).status_code == 200
            body = dict(item_id=item,clinic_id=str(clinic),kind='in',quantity=10,
                        unit_cost='2.125',currency='USD' if region=='US' else 'GBP')
            yield client, factory, settings, manager, body
    finally:
        app.dependency_overrides.pop(get_session, None)
        await engine.dispose()


async def pending(factory, item):
    async with factory() as session:
        return list((await session.scalars(select(SupplyOutbox).where(
            SupplyOutbox.payload['properties']['product_id'].astext == item))).all())


async def make_due(factory, identities):
    async with factory() as session, session.begin():
        rows = (await session.scalars(select(SupplyOutbox).where(SupplyOutbox.event_id.in_(identities)))).all()
        for row in rows:
            row.next_attempt_at = datetime.now(UTC)-timedelta(seconds=1)


@pytest.mark.parametrize('region',['US','UK'])
@pytest.mark.parametrize('failure',['before_storage','after_storage','concurrent'])
def test_durable_restart_retry_and_concurrent_publish(monkeypatch, region, failure):
    async def run():
        async with fixture(monkeypatch,region) as (client,factory,settings,manager,body):
            assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code == 201
            out = dict(body,kind='out',quantity=9,unit_cost=None,currency=None,department='chronic_care')
            assert (await client.post('/inventory/movements',json=out,headers=manager)).status_code == 201
            rows = await pending(factory,body['item_id'])
            assert len(rows)==3 and all(row.delivered_at is None for row in rows)
            identities=[row.event_id for row in rows]
            original=supply_outbox.store_batch
            if failure!='concurrent':
                with monkeypatch.context() as faulty:
                    async def fail(batch):
                        if failure=='after_storage':
                            await original(batch)  # ACK lost after actual DB commit.
                        raise storage.StorageUnavailable('Synthetic storage failure')
                    faulty.setattr(supply_outbox,'store_batch',fail)
                    await supply_outbox.publish_region(settings,region)
                rows=await pending(factory,body['item_id'])
                assert all(row.delivered_at is None and row.error_code=='storage' for row in rows)
                assert all(row.next_attempt_at>row.created_at for row in rows)
                await make_due(factory,identities)
            # No prior process or memory queue is required to resume publication.
            restarted=settings.model_copy(deep=True)
            await asyncio.gather(supply_outbox.publish_region(restarted,region),
                                 supply_outbox.publish_region(restarted,region))
            rows=await pending(factory,body['item_id'])
            assert all(row.delivered_at is not None and row.error_code is None for row in rows)
            async with factory() as session:
                records=(await session.scalars(select(TelemetryRecord).where(
                    TelemetryRecord.tags.contains({'product_id':body['item_id']})))).all()
                assert len(records)==3
                assert {r.event_type for r in records}=={'inbound_order_created','outbound_order_created','stock_threshold_triggered'}
                assert len((await session.scalars(select(TelemetryIngestion).where(TelemetryIngestion.event_id.in_(identities)))).all())==3
                entry=next(r for r in records if r.event_type=='inbound_order_created')
                assert entry.tags['total_cost']=='21.250000' and entry.tags['country']==region
                assert all(not {'actor_id','userId','reason'} & row.payload['properties'].keys() for row in rows)
    asyncio.run(run())


@pytest.mark.parametrize('region',['US','UK'])
@pytest.mark.parametrize('failure',['outbox','threshold'])
def test_capture_failure_rolls_back_business_and_pending_record(monkeypatch,region,failure):
    async def run():
        async with fixture(monkeypatch,region) as (client,factory,settings,manager,body):
            assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code == 201
            with monkeypatch.context() as faulty:
                if failure=='outbox':
                    original=supply_outbox.enqueue
                    async def failed_capture(*args):
                        await original(*args)
                        raise HTTPException(503,'Synthetic capture unavailable')
                    faulty.setattr(supply_outbox,'enqueue',failed_capture)
                else:
                    from app.inventory import thresholds
                    async def failed_quantity(session,*args):
                        await session.execute(text('SELECT 1/0'))
                    faulty.setattr(thresholds,'quantity',failed_quantity)
                out=dict(body,kind='out',quantity=9,unit_cost=None,currency=None,department='chronic_care')
                failed=await client.post('/inventory/movements',json=out,headers=manager)
                assert failed.status_code==503 and 'SELECT' not in failed.text
            rows=await pending(factory,body['item_id'])
            assert len(rows)==1 and rows[0].event_type=='inbound_order_created'
            async with factory() as session:
                assert await session.scalar(select(func.sum(InventoryMovement.delta)).where(
                    InventoryMovement.item_id==UUID(body['item_id'])))==10
                assert await session.scalar(select(func.count()).select_from(InventoryMovement).where(
                    InventoryMovement.item_id==UUID(body['item_id'])))==1
            outsider={'Authorization':'Bearer '+create_access_token(uuid4(),'inventoryManager',clinic_ids=())}
            assert (await client.post('/inventory/movements',json=body,headers=outsider)).status_code==403
            assert len(await pending(factory,body['item_id']))==1
    asyncio.run(run())


def test_conflict_stays_pending_and_regional_filter_is_enforced(monkeypatch):
    async def run():
        async with fixture(monkeypatch) as (client,factory,settings,manager,body):
            assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code==201
            row=(await pending(factory,body['item_id']))[0]
            import json
            event=SUPPLY_MODELS[row.event_type].model_validate_json(json.dumps(row.payload))
            conflicting=event.model_copy(update={'properties':event.properties.model_copy(update={'quantity':999})})
            assert (await storage.store_batch(ValidatedBatch(1,(conflicting,)))).stored==1
            uk=settings.model_copy(update={'telemetry_processing_region':'UK'})
            assert await supply_outbox.publish_region(uk,'US')==0
            assert (await pending(factory,body['item_id']))[0].attempts==0
            await supply_outbox.publish_region(settings,'US')
            row=(await pending(factory,body['item_id']))[0]
            assert row.delivered_at is None and row.error_code=='conflict'
            assert row.payload==event.model_dump(mode='json')
    asyncio.run(run())


def test_periodic_lifecycle_delivers_without_postcommit_signal(monkeypatch):
    async def run():
        async with fixture(monkeypatch) as (client,factory,settings,manager,body):
            assert (await client.post('/inventory/movements',json=body,headers=manager)).status_code==201
            service=incident_producer.IncidentProducer(settings)
            task=supply_outbox.start(None)  # Recovery does not depend on a legacy producer.
            try:
                for _ in range(125):
                    if (await pending(factory,body['item_id']))[0].delivered_at is not None:
                        break
                    await asyncio.sleep(.1)
                else:
                    pytest.fail('Periodic worker did not resume the durable pending fact')
            finally:
                await supply_outbox.stop(task)
                await service.close()
            assert supply_outbox.start(type('Disabled',(),{'settings':settings.model_copy(update={'telemetry_enabled':False})})()) is None
            assert not supply_outbox.enabled(settings.model_copy(update={'app_environment':'production'}),'US')
    asyncio.run(run())
