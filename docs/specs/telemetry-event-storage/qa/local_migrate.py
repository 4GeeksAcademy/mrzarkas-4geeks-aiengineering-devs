"""Apply only0014 to the authorized development database using the new image."""
import json,os,re,subprocess,sys
from pathlib import Path
from urllib.parse import urlparse
path=Path(sys.argv[1]);state=json.loads(path.read_text())
backend=json.loads(subprocess.check_output(['podman','inspect',state['backend']],text=True))[0]
settings=dict(value.split('=',1) for value in backend['Config']['Env'] if '=' in value)
assert settings['APP_ENVIRONMENT']=='development'
assert urlparse(settings['DATABASE_URL']).hostname=='db'
image='docker.io/library/healthcore-inventory-validation-backend:latest'
new_image=json.loads(subprocess.check_output(['podman','image','inspect',image],text=True))[0]['Id']
assert new_image!=state['old_backend_image']
environment=dict(os.environ,**{key:settings[key] for key in ['DATABASE_URL','APP_ENVIRONMENT','JWT_SECRET_KEY']})
args=['podman','run','--rm','--pull=never','--network',state['project']+'_default',
      '-e','DATABASE_URL','-e','APP_ENVIRONMENT','-e','JWT_SECRET_KEY',image,
      'uv','run','--no-sync','alembic','upgrade','0014_telemetry_events']
result=subprocess.run(args,env=environment,text=True,capture_output=True)
if result.returncode:
    print('Migration failed',result.returncode)
    raise SystemExit(result.returncode)
print(result.stdout.strip());print(result.stderr.strip())
def sql(query):
    value=subprocess.run(['podman','exec',state['db'],'sh','-c','exec psql -X -U "$POSTGRES_USER" -d "$POSTGRES_DB" -t -A -v ON_ERROR_STOP=1 -c "$1"','sh',query],text=True,capture_output=True,check=True)
    return value.stdout.strip()
revision=json.loads(sql('SELECT json_agg(version_num) FROM alembic_version'))
assert revision==['0014_telemetry_events']
after={}
for table,before in state['business_table_counts'].items():
    assert re.fullmatch('[a-z_]+',table)
    count=int(sql(f'SELECT count(*) FROM public."{table}"'))
    after[table]=count
    assert count==before,'Existing table count changed: '+table
indexes=json.loads(sql("SELECT json_agg(indexname ORDER BY indexname) FROM pg_indexes WHERE tablename='telemetry_events'"))
assert set(indexes)=={'telemetry_events_pkey','ix_telemetry_events_timestamp','ix_telemetry_events_event_type','ix_telemetry_events_tags'}
state.update(new_backend_image=new_image,migration_revision=revision,business_table_counts_after_migration=after,indexes=indexes,rollback_image_tag='localhost/healthcore-telemetry-baseline:20261209-42a85b0ef288')
path.write_text(json.dumps(state,indent=2));path.chmod(0o600)
print(json.dumps({'revision':revision,'new_image':new_image,'indexes':indexes,'existing_table_counts_preserved':True,'existing_volume':state['volume']}))
