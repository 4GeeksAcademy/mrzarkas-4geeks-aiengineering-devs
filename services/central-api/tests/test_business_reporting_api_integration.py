"""Real HTTP/DB reporting, signed scopes and durable manual execution."""
import asyncio
import json
from datetime import UTC, datetime
from decimal import Decimal, localcontext
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select, update

from app.auth.security import create_access_token
from app.inventory.models import InventoryMovement
from app.main import app
from app.reference_data.models import Jurisdiction
from healthcore_business_performance import clock, jobs
from app.reporting.models import ReportingRequest
from app.reporting.schemas import ExactJSONResponse
from app.telemetry.supply_facts import movement_event
from app.telemetry.supply_outbox import put_event
from test_business_extraction_integration import deliver
from test_business_publication_integration import prepared
from test_telemetry_storage_integration import connection

pytestmark=pytest.mark.integration


async def credentials(factory,role='admin',countries=('US','UK')):
    async with factory() as session:
        ids=tuple((await session.scalars(select(Jurisdiction.id).where(Jurisdiction.key.in_(countries)))).all())
    return {'Authorization':'Bearer '+create_access_token(uuid4(),role,jurisdiction_ids=ids)}


async def wait_status(client,url,headers):
    for _ in range(150):
        response=await client.get(url,headers=headers)
        assert response.status_code==200,response.text
        value=response.json()
        if value['status'] in ('Completed','Incomplete','Failed'):return value
        await asyncio.sleep(.05)
    pytest.fail('Durable reporting worker did not finish')


def test_real_manual_worker_reporting_and_exact_numeric_http(monkeypatch):
    async def run():
        engine,factory,_=connection(monkeypatch)
        monkeypatch.setattr(clock,'now',lambda:datetime(2027,9,1,tzinfo=UTC))
        try:
            requests,costs={},{}
            for country in ('US','UK'):
                requests[country],costs[country]=await prepared(factory,country,8)
                await jobs.register_control(factory,requests[country]['control'])
            admin=await credentials(factory)
            direction=await credentials(factory,'direction')
            # The actual application lifespan starts/stops the durable dispatcher.
            async with app.router.lifespan_context(app):
                async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                    for country in ('US','UK'):
                        body={'month_start':'2027-08-01','country':country}
                        headers=dict(admin,**{'Idempotency-Key':'SYN-API-'+country})
                        response=await client.post('/reporting/pipeline-runs',json=body,headers=headers)
                        assert response.status_code==202,response.text
                        assert response.json()['status']=='Pending' and response.headers['location']==response.json()['status_url']
                        repeat=await client.post('/reporting/pipeline-runs',json=body,headers=headers)
                        assert repeat.status_code==202 and repeat.json()==response.json()
                        finished=await wait_status(client,response.json()['status_url'],admin)
                        assert finished['status']=='Completed' and finished['records_loaded']==1,finished
                    response=await client.get('/reporting/monthly-clinic-supply-performance',params={'month_start':'2027-08-01'},headers=direction)
                    assert response.status_code==200,response.text
                    value=json.loads(response.text,parse_float=Decimal)
                    assert set(value)=={'month_start','clinics'} and len(value['clinics'])==2
                    for row in value['clinics']:
                        assert row['total_supply_cost']==costs[row['country']]
                        assert row['currency']==('USD' if row['country']=='US' else 'GBP')
                        assert set(row)=={'clinic_id','country','total_supply_cost','supply_consumption_count','critical_stockout_count','expiry_risk_count','currency'}
                    assert 'no-store' in response.headers['cache-control']
                    # Valid immutable source facts exercise >float precision through
                    # the real worker and final HTTP response, never a source UPDATE.
                    request=requests['US']
                    events=[]
                    async with factory() as session,session.begin():
                        original=await session.scalar(select(InventoryMovement).where(InventoryMovement.kind=='in',
                            InventoryMovement.jurisdiction_key=='US',InventoryMovement.occurred_at>=request['month_start'],
                            InventoryMovement.occurred_at<request['evaluated_at']))
                        for quantity,unit,total in [(10**18,'999999999999.999999','999999999999999999000000000000'),(1,'0.000001','0.000001')]:
                            movement=InventoryMovement(item_id=original.item_id,clinic_id=original.clinic_id,lot_id=original.lot_id,
                                kind='in',delta=quantity,unit=original.unit,pack_size=1,previous_quantity=1,
                                jurisdiction_id=original.jurisdiction_id,jurisdiction_key='US',actor_id=uuid4(),
                                occurred_at=request['month_start'].replace(day=15),product_category='ppe',
                                unit_cost=Decimal(unit),total_cost=Decimal(total),currency='USD')
                            session.add(movement);await session.flush()
                            event=movement_event(movement,'test');events.append(event);await put_event(session,event)
                    await deliver(factory,events)
                    control=request['control'].model_copy(update={'clinics':(request['control'].clinics[0].model_copy(update={
                        'expected':(request['control'].clinics[0].expected[0]+2,1,1,1)}),)})
                    await jobs.register_control(factory,control)
                    result=await client.post('/reporting/pipeline-runs',json={'month_start':'2027-08-01','country':'US'},
                        headers=dict(admin,**{'Idempotency-Key':'SYN-API-PRECISION'}))
                    assert result.status_code==202
                    assert (await wait_status(client,result.json()['status_url'],admin))['status']=='Completed'
                    response=await client.get('/reporting/monthly-clinic-supply-performance',params={'month_start':'2027-08-01'},headers=direction)
                    assert response.status_code==200,response.text
                    rows=json.loads(response.text,parse_float=Decimal)['clinics']
                    with localcontext() as arithmetic:
                        arithmetic.prec=60
                        expected=costs['US']+Decimal('999999999999999999000000000000')+Decimal('0.000001')
                    assert next(row for row in rows if row['country']=='US')['total_supply_cost']==expected
        finally:await engine.dispose()
    asyncio.run(run())


@pytest.mark.parametrize('role,countries,path,code',[
    ('admin',('US','UK'),'/reporting/monthly-clinic-supply-performance',403),
    ('technology',('US','UK'),'/reporting/monthly-clinic-supply-performance',403),
    ('direction',('US',),'/reporting/monthly-clinic-supply-performance',403),
    ('direction',(),'/reporting/pipeline-runs/latest',403),
    ('inventoryRegional',('US','UK'),'/reporting/pipeline-runs/latest',403),
    ('technology',('US',),'/reporting/pipeline-runs/latest?country=UK',403),
    ('direction',('US','UK'),'/reporting/pipeline-runs/latest?country=FR',422)])
def test_signed_role_scope_filters_are_enforced(monkeypatch,role,countries,path,code):
    async def run():
        engine,factory,_=connection(monkeypatch)
        try:
            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                response=await client.get(path,headers=await credentials(factory,role,countries))
                assert response.status_code==code,response.text
                assert 'no-store' in response.headers['cache-control']
        finally:await engine.dispose()
    asyncio.run(run())


def test_submission_is_durable_idempotent_and_does_not_execute_in_handler(monkeypatch):
    async def run():
        engine,factory,_=connection(monkeypatch)
        monkeypatch.setattr(clock,'now',lambda:datetime(2027,10,1,tzinfo=UTC))
        try:
            admin=await credentials(factory)
            body={'month_start':'2027-09-01','country':'US'}
            headers=dict(admin,**{'Idempotency-Key':'SYN-DURABLE-'+uuid4().hex})
            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                first,second=await asyncio.gather(client.post('/reporting/pipeline-runs',json=body,headers=headers),
                                                  client.post('/reporting/pipeline-runs',json=body,headers=headers))
                assert first.status_code==second.status_code==202 and first.json()==second.json()
                run_id=UUID(first.json()['run_id'])
                async with factory() as session:
                    row=await session.get(ReportingRequest,run_id)
                    assert row.status=='Pending' and row.attempts==0
                conflict=await client.post('/reporting/pipeline-runs',json=dict(body,country='UK'),headers=headers)
                assert conflict.status_code==409
                overlap=await client.post('/reporting/pipeline-runs',json=body,
                    headers=dict(admin,**{'Idempotency-Key':'SYN-OVERLAP-'+uuid4().hex}))
                assert overlap.status_code==409
                assert (await client.get(first.json()['status_url'],headers=admin)).json()['status']=='Pending'
                # A new process/function resumes the committed request; absent
                # registered coverage safely yields Incomplete, never zero publish.
                assert await jobs.process_once(factory,'test')
                status=await client.get(first.json()['status_url'],headers=admin)
                assert status.status_code==200 and status.json()['status']=='Incomplete'
                assert status.json()['records_loaded']==0
                with monkeypatch.context() as later:
                    later.setattr(clock,'now',lambda:datetime(2028,2,1,tzinfo=UTC))
                    replay=await client.post('/reporting/pipeline-runs',json=body,headers=headers)
                    assert replay.status_code==202 and replay.json()==first.json()
                hidden=await client.get(first.json()['status_url'],headers=await credentials(factory,'technology',('UK',)))
                assert hidden.status_code==404
                assert (await client.get('/reporting/pipeline-runs/'+str(uuid4()),headers=admin)).status_code==404
        finally:await engine.dispose()
    asyncio.run(run())


def test_reporting_errors_are_safe_and_manual_scope_validated(monkeypatch):
    async def run():
        engine,factory,_=connection(monkeypatch)
        monkeypatch.setattr(clock,'now',lambda:datetime(2027,9,1,tzinfo=UTC))
        try:
            admin=await credentials(factory)
            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                assert (await client.get('/reporting/pipeline-runs/latest')).status_code==401
                assert (await client.get('/reporting/pipeline-runs/latest',headers={'Authorization':'Bearer invalid'})).status_code==401
                assert (await client.get('/reporting/monthly-clinic-supply-performance?month_start=2027-08-02',headers=await credentials(factory,'direction'))).status_code==422
                assert (await client.get('/reporting/pipeline-runs/latest?unapproved=1',headers=admin)).status_code==422
                body={'month_start':'2027-08-01','country':'US'}
                headers=dict(admin,**{'Idempotency-Key':'SYN-ERROR'})
                response=await client.post('/reporting/pipeline-runs',json=dict(body,unapproved='SYNTHETIC_PRIVATE'),headers=headers)
                assert response.status_code==422 and 'SYNTHETIC_PRIVATE' not in response.text
                assert (await client.post('/reporting/pipeline-runs',json=dict(body,month_end='2027-10-01'),headers=headers)).status_code==422
                assert (await client.post('/reporting/pipeline-runs',json=dict(body,month_start='2027-09-01'),headers=headers)).status_code==422
                assert (await client.post('/reporting/pipeline-runs',json=body,headers=dict(await credentials(factory,'technology',('UK',)),**{'Idempotency-Key':'SYN-SCOPE'}))).status_code==403
                assert (await client.post('/reporting/pipeline-runs',json=dict(body,mode='backfill'),headers=dict(await credentials(factory,'technology'),**{'Idempotency-Key':'SYN-BACKFILL'}))).status_code==403
        finally:await engine.dispose()
    asyncio.run(run())


def test_expired_request_recovery_and_retry_exhaustion(monkeypatch):
    async def run():
        engine,factory,_=connection(monkeypatch)
        monkeypatch.setattr(clock,'now',lambda:datetime(2027,10,1,tzinfo=UTC))
        try:
            admin=await credentials(factory)
            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                response=await client.post('/reporting/pipeline-runs',json={'month_start':'2027-09-01','country':'UK'},
                    headers=dict(admin,**{'Idempotency-Key':'SYN-RECOVER-'+uuid4().hex}))
                assert response.status_code==202
                run_id=UUID(response.json()['run_id'])
                async with factory() as session,session.begin():
                    row=await session.get(ReportingRequest,run_id)
                    row.status='Running';row.worker_token=uuid4();row.attempts=3;row.lease_until=func.clock_timestamp()
                await jobs.process_once(factory,'test')
                response=await client.get(response.json()['status_url'],headers=admin)
                assert response.status_code==200 and response.json()['status']=='Failed'
                assert response.json()['error_code']=='RETRIES_EXHAUSTED'
        finally:await engine.dispose()
    asyncio.run(run())


def test_exact_json_decimal_number_contract():
    value=Decimal('999999999999999999000000000000.000001')
    response=ExactJSONResponse({'cost':value})
    assert json.loads(response.body,parse_float=Decimal)['cost']==value
    assert b'"cost":999999999999999999000000000000.000001' in response.body
    schema=app.openapi()['components']['schemas']['ClinicPerformance']['properties']['total_supply_cost']
    assert schema['type']=='number'


def test_reporting_access_logs_keep_status_and_remove_query_and_path_values():
    import logging
    from app.reporting.privacy import ReportingAccessFilter
    record=logging.LogRecord('uvicorn.access',logging.INFO,'',0,'%s %s %s %s %s',
        ('127.0.0.1','GET','/reporting/pipeline-runs/SYNTHETIC_PRIVATE?unapproved=SYNTHETIC_QUERY','1.1',422),None)
    assert ReportingAccessFilter().filter(record)
    assert 'SYNTHETIC_PRIVATE' not in record.getMessage() and 'SYNTHETIC_QUERY' not in record.getMessage()
    assert '422' in record.getMessage() and '{run_id}' in record.getMessage()


def test_different_keys_racing_same_month_have_one_durable_request(monkeypatch):
    async def run():
        engine,factory,_=connection(monkeypatch)
        monkeypatch.setattr(clock,'now',lambda:datetime(2027,10,1,tzinfo=UTC))
        try:
            admin=await credentials(factory)
            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                body={'month_start':'2027-09-01','country':'US'}
                responses=await asyncio.gather(*(client.post('/reporting/pipeline-runs',json=body,
                    headers=dict(admin,**{'Idempotency-Key':'SYN-RACE-'+uuid4().hex})) for _ in range(2)))
                assert sorted(response.status_code for response in responses)==[202,409]
                accepted=next(response for response in responses if response.status_code==202)
                assert await jobs.process_once(factory,'test')
                assert (await client.get(accepted.json()['status_url'],headers=admin)).json()['status']=='Incomplete'
        finally:await engine.dispose()
    asyncio.run(run())


def test_latest_month_ignores_newer_partial_publication_and_poll_is_scoped(monkeypatch):
    async def run():
        engine,factory,_=connection(monkeypatch)
        try:
            from test_business_publication_integration import publish
            for country in ('US','UK'):
                request,_=await prepared(factory,country,11)
                await publish(factory,request)
            partial,_=await prepared(factory,'UK',12)
            publication=await publish(factory,partial)
            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                direction=await credentials(factory,'direction')
                response=await client.get('/reporting/monthly-clinic-supply-performance',headers=direction)
                assert response.status_code==200 and response.json()['month_start']=='2027-11-01'
                partial_report=await client.get('/reporting/monthly-clinic-supply-performance?month_start=2027-12-01',headers=direction)
                assert partial_report.status_code==503
                known=await client.get('/reporting/pipeline-runs/'+publication['run_id'],headers=await credentials(factory,'technology',('UK',)))
                assert known.status_code==200 and known.json()['status']=='Completed'
                concealed=await client.get('/reporting/pipeline-runs/'+publication['run_id'],headers=await credentials(factory,'technology',('US',)))
                assert concealed.status_code==404
        finally:await engine.dispose()
    asyncio.run(run())


def test_lost_submission_commit_ack_recovers_original_receipt(monkeypatch):
    async def run():
        from contextlib import asynccontextmanager
        from sqlalchemy.ext.asyncio import AsyncSession,async_sessionmaker
        from app.reporting import router
        engine,factory,_=connection(monkeypatch)
        monkeypatch.setattr(clock,'now',lambda:datetime(2027,10,1,tzinfo=UTC))
        class LostAckSession(AsyncSession):
            async def execute(self,statement,*args,**kwargs):
                result=await super().execute(statement,*args,**kwargs)
                if getattr(statement,'is_insert',False) and statement.table.name=='pipeline_requests':self.info['lost_ack']=True
                return result
            @asynccontextmanager
            async def begin(self):
                async with super().begin() as transaction:yield transaction
                if self.info.get('lost_ack'):raise RuntimeError('SYNTHETIC_PRIVATE lost receipt after real commit')
        faulty=async_sessionmaker(engine,class_=LostAckSession,expire_on_commit=False)
        try:
            headers=dict(await credentials(factory),**{'Idempotency-Key':'SYN-LOST-RECEIPT-'+uuid4().hex})
            body={'month_start':'2027-09-01','country':'UK'}
            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                with monkeypatch.context() as lost:
                    lost.setattr(router,'factory',lambda:faulty)
                    response=await client.post('/reporting/pipeline-runs',json=body,headers=headers)
                assert response.status_code==503 and 'SYNTHETIC_PRIVATE' not in response.text
                async with factory() as session:
                    rows=(await session.scalars(select(ReportingRequest).where(ReportingRequest.country=='UK',
                        ReportingRequest.month_start==datetime(2027,9,1).date(),ReportingRequest.status=='Pending'))).all()
                    assert len(rows)==1
                    run_id=rows[0].run_id
                retry=await client.post('/reporting/pipeline-runs',json=body,headers=headers)
                assert retry.status_code==202 and retry.json()['run_id']==str(run_id)
                assert await jobs.process_once(factory,'test')
                assert (await client.get(retry.json()['status_url'],headers=headers)).json()['status']=='Incomplete'
        finally:await engine.dispose()
    asyncio.run(run())
