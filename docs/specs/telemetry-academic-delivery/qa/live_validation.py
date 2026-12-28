"""Real HTTP + populated migration on a newly created synthetic QA database only."""
import asyncio
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from urllib.parse import quote
from urllib.request import Request, urlopen
from uuid import uuid4
from datetime import UTC, datetime, timedelta

root = Path(__file__).resolve().parents[4]
api = root / 'services/central-api'
python = str(api / '.venv/bin/python')
state = json.loads(Path(sys.argv[1]).read_text())
container = state['container']
assert container.startswith('hc-telemetry-storage-')
metadata = json.loads(subprocess.check_output(['podman', 'inspect', container], text=True))[0]
assert metadata['Config']['Labels']['io.healthcore.telemetry-validation'] == 'true'
assert not metadata.get('Mounts')
name = 'hc_rem_live_' + uuid4().hex
subprocess.run(['podman', 'exec', container, 'createdb', '-U', 'postgres', name], check=True)
url = f"postgresql+asyncpg://postgres:{quote(state['password'])}@127.0.0.1:{state['port']}/{name}"
env = dict(os.environ, DATABASE_URL=url, APP_ENVIRONMENT='test', RAG_ENABLED='false',
           TELEMETRY_ENABLED='true', TELEMETRY_PROCESSING_REGION='',
           JWT_SECRET_KEY=secrets.token_urlsafe(48), PYTHONPATH=str(api))
for prefix in ['TELEMETRY_', 'TELEMETRY_US_', 'TELEMETRY_UK_']:
    for purpose in ['USER_KEY', 'SUBJECT_KEY', 'CLINIC_KEY', 'CONTEXT_KEY', 'RESOURCE_KEY']:
        env[prefix + purpose] = secrets.token_urlsafe(48)
prelude = "from app.core.config import Settings; Settings.model_config['env_file']=None; "
def child(source):
    result = subprocess.run([python, '-c', prelude + source], cwd=tempfile.gettempdir(), env=env,
                            capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError('Isolated validation subprocess failed; private details withheld')
    return result.stdout.strip()

migration = f"from alembic.config import Config; from alembic import command; c=Config({str(api/'alembic.ini')!r}); c.set_main_option('script_location',{str(api/'alembic')!r}); "
child(migration + "command.upgrade(c,'0014_telemetry_events')")
identity = str(uuid4())
legacy = f'''import asyncio
from datetime import UTC,datetime
from sqlalchemy import select,func
from app.db.session import SessionLocal,engine
from app.telemetry.models import TelemetryRecord
async def prepare():
    async with SessionLocal() as session,session.begin():
        session.add(TelemetryRecord(timestamp=datetime(2020,1,1,tzinfo=UTC),service='backoffice',event_type='navigation_viewed',level='info',value=None,message=None,tags={{'eventId':{identity!r},'environment':'test','jurisdiction':None,'view':'landing','schemaVersion':'1.3.0'}}))
    await engine.dispose()
asyncio.run(prepare())
'''
child(legacy)
child(migration + "command.upgrade(c,'head'); command.upgrade(c,'head')")
check = '''import asyncio,json
from sqlalchemy import text
from app.db.session import engine
async def verify():
    async with engine.connect() as conn:
        assert await conn.scalar(text('SELECT count(*) FROM telemetry_events'))==1
        assert await conn.scalar(text('SELECT count(*) FROM telemetry_ingestion'))==0
        assert await conn.scalar(text("SELECT count(*) FROM information_schema.columns WHERE table_name='telemetry_events'"))==8
    await engine.dispose()
asyncio.run(verify())
'''
child(check)
child("import asyncio; from app.catalogs.seed import seed_catalogs; from app.reference_data.seed import seed_reference_data; from app.db.session import engine; exec('async def seeds():\\n    await seed_catalogs()\\n    await seed_reference_data()\\n    await engine.dispose()'); asyncio.run(seeds())")
with socket.socket() as listener:
    listener.bind(('127.0.0.1', 0))
    port = listener.getsockname()[1]
base = f'http://127.0.0.1:{port}'
log = tempfile.TemporaryFile()
startup = f"import uvicorn; uvicorn.run('app.main:app',host='127.0.0.1',port={port},log_level='warning')"
clock = '''from app.telemetry import supply_observations
from datetime import UTC,datetime,timedelta
scan=supply_observations.scan_region
async def aged_scan(settings,country):
    return await scan(settings,country,at=datetime.now(UTC)+timedelta(days=1))
supply_observations.scan_region=aged_scan
'''
fault = '''from app.telemetry import supply_outbox
from app.telemetry.storage import StorageUnavailable
async def unavailable(batch):
    raise StorageUnavailable('Synthetic outbox publication unavailable')
supply_outbox.store_batch=unavailable
'''
injection = f'exec({(clock+fault)!r}); ' if '--outbox-restart' in sys.argv else ''
server = subprocess.Popen([python, '-c', prelude + injection + startup], cwd=tempfile.gettempdir(), env=env, stdout=log, stderr=log)
def http(path, data=None, token=None, context=None, method=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    if context:
        headers['X-Telemetry-Context'] = context
    request = Request(base + path, data=json.dumps(data).encode() if data is not None else None, headers=headers, method=method)
    with urlopen(request, timeout=10) as response:
        return json.load(response)
try:
    for attempt in range(100):
        if server.poll() is not None:
            raise RuntimeError('Synthetic server exited before readiness')
        try:
            http('/openapi.json')
            break
        except OSError:
            time.sleep(.1)
    else:
        raise RuntimeError('Synthetic server readiness timed out')
    def token(role, clinics=None):
        body = {'actor_id': str(uuid4()), 'role': role}
        if clinics:
            body['clinic_ids'] = clinics
        return http('/auth/tokens', body)['access_token']
    engineering = token('technology')
    context = http('/telemetry/context', {'clinicId': None}, engineering)
    captured = datetime.now(UTC).isoformat()
    raw = [dict(eventId=str(uuid4()), timestamp=captured, sessionId=context['sessionId'], userId=context['userId'],
                schemaVersion='1.3.0', requestId=None, event_type='navigation_viewed',
                properties={'jurisdiction': None, 'environment': 'test', 'view': 'incident_queue'}) for _ in range(20)]
    receipt = http('/telemetry/events', {'events': raw}, engineering, context['contextToken'])
    replay = http('/telemetry/events', {'events': raw}, engineering, context['contextToken'])
    assert receipt == replay == {'received': 20, 'stored': 20, 'rejected': 0}
    conflict = dict(raw[0], properties=dict(raw[0]['properties'], view='landing'))
    fresh = dict(raw[0], eventId=str(uuid4()))
    partial = http('/telemetry/events', {'events': [conflict, None, fresh]}, engineering, context['contextToken'])
    assert partial == {'received': 3, 'stored': 1, 'rejected': 2}
    administrator = token('admin')
    clinics = http('/management/reference-data/clinics?limit=100', token=administrator)['items']
    clinic = next(value['id'] for value in clinics if value['key'] == 'dev-us-clinic-01')
    inventory_admin = token('inventoryAdmin')
    manager = token('inventoryManager', [clinic])
    item_body={'title': 'Synthetic remediation supply', 'product_code': 'SYN-REM-' + uuid4().hex, 'unit': 'piece'}
    if '--outbox-restart' in sys.argv:
        item_body.update(product_category='ppe',expiry_date=(datetime.now(UTC).date()+timedelta(days=31)).isoformat())
    item = http('/inventory/items', item_body, inventory_admin)['id']
    http(f'/inventory/items/{item}/clinics/{clinic}/configuration', {'reorder_point': 2}, manager)
    movements=[]
    for kind, quantity in [('in',5),('out',4 if '--outbox-restart' in sys.argv else 1)]:
        body={'item_id':item,'clinic_id':clinic,'kind':kind,'quantity':quantity}
        if '--outbox-restart' in sys.argv:
            body.update({'unit_cost':'2.125','currency':'USD'} if kind=='in' else {'department':'chronic_care'})
        movements.append(http('/inventory/movements',body,manager)['id'])
    if '--outbox-restart' in sys.argv:
        from urllib.error import HTTPError
        try:
            http('/inventory/movements',dict(item_id=item,clinic_id=clinic,kind='in',quantity=1,stock=999),manager)
        except HTTPError as failure:
            assert failure.code==422
        else:
            raise AssertionError('Direct stock must remain rejected')
        # The first process advances only the scanner's synthetic clock one day:
        # an existing date enters the30d window without edits or stock reads.
    for _ in range(40):
        http('/health')
    # Existing best-effort producers flush at 20 or10s; wait for their actual DB writes.
    time.sleep(11)
    end = datetime.now(UTC)
    start = end - timedelta(hours=1)
    result = http('/telemetry/report?start_date=' + quote(start.isoformat()) + '&end_date=' + quote(end.isoformat()), token=engineering)
    metrics = result['metrics']
    assert any(row['event_type'] == 'navigation_viewed' and row['count'] == 21 for row in metrics['events_per_day'])
    assert metrics['api_latency_per_day']
    if '--outbox-restart' not in sys.argv:
        assert all(row['error_rate'] == 0 for row in metrics['error_rate_by_type'])
    counts = child(f'''import asyncio,json
from sqlalchemy import text
from app.db.session import engine
from app.telemetry.analysis import TECHNICAL_TYPES
from datetime import datetime
async def counts():
    async with engine.connect() as conn:
        total=await conn.scalar(text("SELECT count(DISTINCT tags->>'eventId') FROM telemetry_events WHERE timestamp>=:start AND timestamp<:end AND tags->>'jurisdiction' IS NULL AND tags->>'environment'='test' AND event_type=ANY(:types)"),{{'start':datetime.fromisoformat({start.isoformat()!r}),'end':datetime.fromisoformat({end.isoformat()!r}),'types':list(TECHNICAL_TYPES)}})
        movements=await conn.scalar(text('SELECT count(*) FROM inventory_movement'))
        balance=int(await conn.scalar(text('SELECT sum(delta) FROM inventory_movement')))
        inbound=await conn.scalar(text("SELECT count(*) FROM telemetry_events WHERE event_type='inbound_order_completed'"))
        outbound=await conn.scalar(text("SELECT count(*) FROM telemetry_events WHERE event_type='outbound_order_completed'"))
        print(json.dumps({{'technical_events':total,'movements':movements,'balance':balance,'inbound_events':inbound,'outbound_events':outbound}}))
    await engine.dispose()
asyncio.run(counts())
''')
    counts = json.loads(counts)
    assert sum(row['count'] for row in metrics['events_per_day']) == counts['technical_events']
    assert counts['movements'] == 2 and counts['balance'] == (1 if '--outbox-restart' in sys.argv else 4)
    assert counts['inbound_events'] == counts['outbound_events'] == 1
    evidence = {'status': 'PASS_REAL_POSTGRESQL_AND_HTTP', 'populated_upgrade': '0014->0015 preserved1 historical row and8 columns; no fabricated receipt',
                'receipt': receipt, 'replay': replay, 'partial': partial, 'observed': counts,
                'report': result, 'scope': 'synthetic general technical; inventory actual HTTP operations; browser not run'}
    target = root / 'docs/specs/telemetry-academic-delivery/evidence/live-results.json'
    target.write_text(json.dumps(evidence, indent=2) + '\n')
    if '--outbox-restart' in sys.argv:
        inspect = '''import asyncio,json
from sqlalchemy import text
from app.db.session import engine
async def inspect():
    async with engine.connect() as conn:
        pending=await conn.scalar(text('SELECT count(*) FROM telemetry_supply_outbox WHERE delivered_at IS NULL'))
        delivered=await conn.scalar(text('SELECT count(*) FROM telemetry_supply_outbox WHERE delivered_at IS NOT NULL'))
        captured=await conn.scalar(text("SELECT count(*) FROM telemetry_events WHERE event_type IN ('inbound_order_created','outbound_order_created','stock_threshold_triggered','direct_stock_edit_rejected','supply_expiry_flagged')"))
        movements=await conn.scalar(text('SELECT count(*) FROM inventory_movement'))
        balance=int(await conn.scalar(text('SELECT sum(delta) FROM inventory_movement')))
        print(json.dumps(dict(pending=pending,delivered=delivered,captured=captured,movements=movements,balance=balance)))
    await engine.dispose()
asyncio.run(inspect())
'''
        before=json.loads(child(inspect))
        assert before == dict(pending=5,delivered=0,captured=0,movements=2,balance=1)
        server.terminate();server.wait(timeout=15)
        # A genuinely new process resumes the same durable DB state, with no
        # original tasks/actor in memory and no repeat business requests.
        server = subprocess.Popen([python, '-c', prelude + f'exec({clock!r}); ' + startup], cwd=tempfile.gettempdir(), env=env, stdout=log, stderr=log)
        for _ in range(35):
            after=json.loads(child(inspect))
            if after['pending']==0:
                break
            if server.poll() is not None:
                raise RuntimeError('Restarted synthetic API exited')
            time.sleep(.5)
        else:
            raise RuntimeError('Restarted API did not resume pending outbox records')
        assert after == dict(pending=0,delivered=5,captured=5,movements=2,balance=1)
        (root/'docs/specs/telemetry-academic-delivery/evidence/outbox-live-restart.json').write_text(
            json.dumps(dict(status='PASS_REAL_PROCESS_RESTART',before=before,after=after,
                scope='isolated synthetic PostgreSQL; new API process; no repeated movements'),indent=2)+'\n')
    if '--browser' in sys.argv:
        import re
        ui = root / 'uis/backoffice'
        import shutil
        node = os.getenv('HC_NODE_BINARY') or shutil.which('node')
        assert node and subprocess.check_output([node, '-p', 'process.versions.node'], text=True).split('.')[0] == '24', 'Node24 required'
        source_ui = ui
        ui = Path(tempfile.mkdtemp(prefix='hc-supply-browser-')) / 'backoffice'
        shutil.copytree(source_ui, ui, ignore=shutil.ignore_patterns('node_modules','.next','.git','.env','.env.*','test-results','playwright-report'))
        # A clean frozen installation may live outside the workspace to preserve
        # preexisting modules and avoid generated files in the source tree.
        modules = Path(os.getenv('HC_VALIDATION_NODE_MODULES') or source_ui/'node_modules').resolve()
        package = json.loads((modules/'next/package.json').read_text())
        expected = json.loads((source_ui/'package.json').read_text())['dependencies']['next']
        assert package['version'] == expected, 'Validation must use the approved locked Next version'
        (ui/'node_modules').symlink_to(modules, target_is_directory=True)
        subprocess.run([node,str(ui/'scripts/sync-assets.mjs')],cwd=ui,check=True)
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0)); ui_port=sock.getsockname()[1]
        ui_base=f'http://127.0.0.1:{ui_port}'
        ui_env=dict(os.environ,APP_ENVIRONMENT='test',TELEMETRY_ENABLED='true',BACKEND_URL=base,
                    NEXT_TELEMETRY_DISABLED='1',NODE_PATH=os.getenv('NODE_PATH',''))
        ui_log=tempfile.TemporaryFile()
        frontend=subprocess.Popen([node,str(ui/'node_modules/next/dist/bin/next'),'dev','--webpack','--hostname','127.0.0.1','--port',str(ui_port)],cwd=ui,env=ui_env,stdout=ui_log,stderr=ui_log)
        startup_retried = False
        try:
            for attempt in range(150):
                if frontend.poll() is not None:
                    ui_log.seek(0)
                    startup = ui_log.read().decode(errors='replace')
                    if not startup_retried and 'Retry the same command' in startup:
                        startup_retried = True
                        print('Next emitted an observed dependency security-upgrade notice; retrying the same isolated startup once, without upgrading dependencies.',flush=True)
                        frontend=subprocess.Popen([node,str(ui/'node_modules/next/dist/bin/next'),'dev','--webpack','--hostname','127.0.0.1','--port',str(ui_port)],cwd=ui,env=ui_env,stdout=ui_log,stderr=ui_log)
                        continue
                    print(re.sub(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+','[REDACTED]',startup)[-2500:],flush=True)
                    raise RuntimeError('Temporary Next server exited')
                try:
                    with urlopen(ui_base+'/next/inventory/items',timeout=2): pass
                    break
                except OSError: time.sleep(.2)
            else: raise RuntimeError('Temporary Next readiness failed')
            browser_path=root/'docs/specs/telemetry-academic-delivery/evidence/business-browser-results.json'
            browser_env=dict(ui_env,HC_SYNTHETIC_TESTS='1',BACKOFFICE_TEST_URL=ui_base,BACKOFFICE_TEST_API=base,HC_SUPPLY_BROWSER_RESULT=str(browser_path),HC_ACADEMIC_SCREENSHOTS=str(root/'docs/specs/telemetry-academic-delivery/evidence'))
            result=subprocess.run([node,str(ui/'node_modules/@playwright/test/cli.js'),'test','tests/e2e/supply-telemetry.spec.ts','--reporter=list'],cwd=ui,env=browser_env,text=True,capture_output=True)
            clean=re.sub(r'eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+','[REDACTED]',result.stdout+result.stderr)
            (root/'docs/specs/telemetry-academic-delivery/evidence/business-browser-tests.txt').write_text(clean)
            print(clean[-3500:],flush=True)
            if result.returncode: raise RuntimeError('Browser validation failed; see redacted evidence')
            browser=json.loads(browser_path.read_text())
            observed=child(f"import asyncio,json; from sqlalchemy import select; from app.db.session import SessionLocal,engine; from app.telemetry.models import TelemetryRecord; exec(\"async def check():\\n    async with SessionLocal() as session:\\n        rows=(await session.scalars(select(TelemetryRecord).where(TelemetryRecord.tags.contains({{'product_id':{browser['item_id']!r}}})))).all()\\n        print(json.dumps({{r.event_type:r.tags for r in rows}}))\\n    await engine.dispose()\"); asyncio.run(check())")
            events=json.loads(observed)
            assert set(events)=={'inbound_order_created','outbound_order_created','stock_threshold_triggered','direct_stock_edit_rejected','supply_expiry_flagged'}
            assert events['inbound_order_created']['total_cost']=='21.250000'
            assert events['outbound_order_created']['department']=='general_consultation'
            assert events['stock_threshold_triggered']['quantity']==1
            assert events['supply_expiry_flagged']['lot_id']==browser['lot_id']
            browser['canonical_events']=events;browser['sql_verified']=True
            browser_path.write_text(json.dumps(browser,indent=2)+'\n')
        finally:
            frontend.terminate()
            try:frontend.wait(timeout=15)
            except subprocess.TimeoutExpired:frontend.kill();frontend.wait()
            ui_log.close()
    if '--coverage' in sys.argv:
        source = '''import asyncio,json
from datetime import UTC,datetime
from app.db.session import SessionLocal,engine
from app.telemetry.source_coverage import source_coverage
async def check():
    reports=[]
    for country in ('US','UK'):
        async with SessionLocal() as session:
            reports.append(await source_coverage(session,datetime(2020,1,1,tzinfo=UTC),datetime.now(UTC),environment='test',country=country))
    print(json.dumps(reports))
    await engine.dispose()
asyncio.run(check())
'''
        reports=json.loads(child(source))
        assert all(report['completeness']=='UNPROVEN' for report in reports)
        assert reports[0]['sources']['inbound_order_created']['expected'] >= 1
        # The legacy HTTP fixture deliberately omits purchase metadata: existence
        # of a capture must never be mistaken for a complete reporting source.
        if '--outbox-restart' in sys.argv:
            assert reports[0]['sources']['inbound_order_created']['incomplete_source'] == 0
        else:
            assert reports[0]['sources']['inbound_order_created']['incomplete_source'] >= 1
        path=root/'docs/specs/telemetry-academic-delivery/evidence/business-source-coverage.json'
        path.write_text(json.dumps({'scope':'isolated synthetic QA only','reports':reports},indent=2)+'\n')
    print(json.dumps({key: value for key,value in evidence.items() if key != 'report'}))
finally:
    server.terminate()
    try:
        server.wait(timeout=20)
    except subprocess.TimeoutExpired:
        server.kill()
        server.wait()
    log.close()
