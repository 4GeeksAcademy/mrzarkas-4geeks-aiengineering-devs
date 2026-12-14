"""Read-only safety checks and a private recovery dump for authorized local activation."""
import hashlib, json, os, re, subprocess, tempfile
from pathlib import Path

project='healthcore-inventory-validation'
backend=project+'-backend-1';db=project+'-db-1'
def metadata(name):return json.loads(subprocess.check_output(['podman','inspect',name],text=True))[0]
b=metadata(backend);d=metadata(db)
environment=dict(value.split('=',1) for value in b['Config']['Env'] if '=' in value)
assert environment['APP_ENVIRONMENT']=='development'
assert b['Config']['Labels']['com.docker.compose.project']==project
volumes=[m['Name'] for m in d['Mounts'] if m['Type']=='volume']
assert volumes==[project+'_mvp-postgres-data']
def sql(query):
    result=subprocess.run(['podman','exec',db,'sh','-c','exec psql -X -U "$POSTGRES_USER" -d "$POSTGRES_DB" -t -A -v ON_ERROR_STOP=1 -c "$1"','sh',query],text=True,capture_output=True,check=True)
    return result.stdout.strip()
checks=json.loads(sql("SELECT json_build_object('revision',(SELECT json_agg(version_num) FROM alembic_version),'telemetry_table_exists',to_regclass('public.telemetry_events') IS NOT NULL,'non_dev_clinics',(SELECT count(*) FROM reference_clinic WHERE key NOT LIKE 'dev-%'),'non_synthetic_products',(SELECT count(*) FROM inventory_item WHERE product_code NOT LIKE 'SYN-%'),'incidents',(SELECT count(*) FROM operational_incident),'movement_reasons_without_synthetic_marker',(SELECT count(*) FROM inventory_movement WHERE reason IS NOT NULL AND reason !~* '(synthetic|sint[eé]tic|test|prueba|demo|integration|integraci[oó]n)'))"))
assert checks['revision']==['0013_inventory_flows'] and not checks['telemetry_table_exists']
assert all(checks[key]==0 for key in ['non_dev_clinics','non_synthetic_products','incidents','movement_reasons_without_synthetic_marker'])
tables=json.loads(sql("SELECT json_agg(table_name ORDER BY table_name) FROM information_schema.tables WHERE table_schema='public'"))
counts={}
for table in tables:
    assert re.fullmatch('[a-z_]+',table)
    counts[table]=int(sql(f'SELECT count(*) FROM public."{table}"'))
work=Path(tempfile.mkdtemp(prefix='hc-telemetry-local-activation-',dir='/private/tmp'));work.chmod(0o700)
dump=work/'database-before.dump'
with dump.open('wb') as output:
    subprocess.run(['podman','exec',db,'sh','-c','exec pg_dump -Fc --no-owner --no-acl -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],stdout=output,stderr=subprocess.PIPE,check=True)
dump.chmod(0o600)
with dump.open('rb') as source:
    result=subprocess.run(['podman','exec','-i',db,'pg_restore','--list'],stdin=source,capture_output=True,check=True)
entries=sum(bool(line) and not line.startswith(b';') for line in result.stdout.splitlines())
assert entries>0
state={'project':project,'backend':backend,'db':db,'volume':volumes[0],'old_backend_image':b['Image'],'old_backend_id':b['Id'],'preflight':checks,'business_table_counts':counts,'backup':str(dump),'backup_bytes':dump.stat().st_size,'backup_sha256':hashlib.sha256(dump.read_bytes()).hexdigest(),'backup_manifest_entries':entries,'preexisting_container_ids':{name:metadata(project+'-'+name+'-1')['Id'] for name in ['db','qdrant','frontend','backoffice','backoffice-next']}}
path=work/'state.json';path.write_text(json.dumps(state,indent=2));path.chmod(0o600)
print(json.dumps({'state_file':str(path),'backup':str(dump),'backup_bytes':state['backup_bytes'],'backup_manifest_entries':entries,'baseline_revision':checks['revision'],'synthetic_checks':checks,'business_table_counts':counts,'old_backend_image':b['Image'],'volume':volumes[0]}))
