"""Isolated QA stack using existing images and read-only application source."""
import json, os, secrets, socket, subprocess, sys, time, tempfile
from pathlib import Path
from urllib.parse import quote

root = Path(__file__).resolve().parents[4]
api = root/'services/central-api'
state_path = Path(sys.argv[1]); state=json.loads(state_path.read_text())
def run(*args, env=None):
    result=subprocess.run(['podman',*args],env=env,text=True,capture_output=True)
    if result.returncode:
        print((result.stderr+result.stdout).replace(state['password'],'[REDACTED]')[:1600])
        raise SystemExit(result.returncode)
    return result.stdout.strip()
meta=json.loads(run('inspect',state['container']))[0]
assert meta['Config']['Labels']['io.healthcore.telemetry-validation']=='true' and not meta.get('Mounts')
suffix=secrets.token_hex(5)
network=sys.argv[2] if len(sys.argv)>2 else 'hc-tel-storage-net-'+suffix
if len(sys.argv)>2:
    network_metadata=json.loads(run('network','inspect',network))[0]
    assert network_metadata['labels']['io.healthcore.telemetry-validation']=='true'
    assert network in meta['NetworkSettings']['Networks']
names={'api':'hc-tel-storage-api-'+suffix,'ui':'hc-tel-storage-ui-'+suffix,'proxy':'hc-tel-storage-proxy-'+suffix}
if len(sys.argv)==2:
    run('network','create','--label','io.healthcore.telemetry-validation=true',network)
    run('network','connect',network,state['container'])
    run('exec',state['container'],'psql','-U','postgres','-d','telemetry_validation','-v','ON_ERROR_STOP=1','-c','CREATE DATABASE telemetry_storage_e2e')
env=dict(os.environ,APP_ENVIRONMENT='test',RAG_ENABLED='false',TELEMETRY_ENABLED='true',TELEMETRY_PROCESSING_REGION='',
         DATABASE_URL=f"postgresql+asyncpg://postgres:{quote(state['password'])}@127.0.0.1:{state['port']}/telemetry_storage_e2e",
         JWT_SECRET_KEY=secrets.token_urlsafe(48),PYTHONPATH=str(api))
for prefix in ['TELEMETRY_','TELEMETRY_US_','TELEMETRY_UK_']:
    for purpose in ['USER_KEY','SUBJECT_KEY','CLINIC_KEY','CONTEXT_KEY','RESOURCE_KEY']:
        env[prefix+purpose]=secrets.token_urlsafe(48)
code=f"from app.core.config import Settings; Settings.model_config['env_file']=None; from alembic.config import Config; from alembic import command; c=Config({str(api/'alembic.ini')!r}); c.set_main_option('script_location',{str(api/'alembic')!r}); command.upgrade(c,'head'); import asyncio; from app.catalogs.seed import seed_catalogs; from app.reference_data.seed import seed_reference_data; from app.db.session import engine; exec('async def seed_all():\\n    await seed_catalogs()\\n    await seed_reference_data()\\n    await engine.dispose()'); asyncio.run(seed_all())"
result=subprocess.run([str(api/'.venv/bin/python'),'-c',code],cwd=tempfile.gettempdir(),env=env,capture_output=True,text=True) if len(sys.argv)==2 else subprocess.CompletedProcess([],0,'','')
if result.returncode:
    print((result.stderr+result.stdout).replace(state['password'],'[REDACTED]')[:2000]);raise SystemExit(result.returncode)
env['DATABASE_URL']=f"postgresql+asyncpg://postgres:{quote(state['password'])}@{state['container']}:5432/telemetry_storage_e2e"
keys=[k for k in env if k.startswith('TELEMETRY_')]+['APP_ENVIRONMENT','RAG_ENABLED','DATABASE_URL','JWT_SECRET_KEY']
args=['run','-d','--rm','--name',names['api'],'--network',network,'--network-alias','backend',
      '--label','io.healthcore.telemetry-validation=true','-p','127.0.0.1::8000',
      '-v',f'{api}/app:/workspace/services/central-api/app:ro',
      '--entrypoint','/workspace/services/central-api/.venv/bin/python']
for key in keys:args+=['-e',key]
args+=['--pull=never','docker.io/library/healthcore-inventory-validation-backend:latest','-c',
       "from app.core.config import Settings; Settings.model_config['env_file']=None; import uvicorn; uvicorn.run('app.main:app',host='0.0.0.0',port=8000,access_log=False,log_level='critical')"]
run(*args,env=env)
ui_env=dict(os.environ,APP_ENVIRONMENT='test',TELEMETRY_ENABLED='true',BACKEND_URL='http://backend:8000')
run('run','-d','--rm','--name',names['ui'],'--network',network,'--network-alias','backoffice-next',
    '--label','io.healthcore.telemetry-validation=true','-e','APP_ENVIRONMENT','-e','TELEMETRY_ENABLED','-e','BACKEND_URL',
    '--pull=never','docker.io/library/healthcore-inventory-validation-backoffice-next:latest',env=ui_env)
sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
proxy_env=dict(ui_env,BACKOFFICE_TELEMETRY_ENDPOINT=f'http://127.0.0.1:{port}/telemetry/events')
run('run','-d','--rm','--name',names['proxy'],'--network',network,'--label','io.healthcore.telemetry-validation=true',
    '-p',f'127.0.0.1:{port}:80','-e','APP_ENVIRONMENT','-e','TELEMETRY_ENABLED','-e','BACKOFFICE_TELEMETRY_ENDPOINT',
    '-v',f'{root}/uis/backoffice/operational-incidents:/usr/share/nginx/html:ro',
    '-v',f'{root}/uis/backoffice/nginx/next.conf.template:/etc/nginx/templates/default.conf.template:ro',
    '--pull=never','docker.io/library/nginx:1.27-alpine',env=proxy_env)
state.update(e2e_network=network,e2e_containers=names,e2e_api_port=int(run('port',names['api'],'8000/tcp').rsplit(':',1)[1]),e2e_ui_port=port)
state_path.write_text(json.dumps(state));state_path.chmod(0o600)
print(json.dumps({'e2e_containers':names,'network':network,'api_port':state['e2e_api_port'],'ui_port':port,'database':'telemetry_storage_e2e','source':'read-only','existing_stack':'unchanged'}))
