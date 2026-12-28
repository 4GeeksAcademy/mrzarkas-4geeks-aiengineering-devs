"""Run only against the new synthetic tmpfs PostgreSQL container, never .env."""
import json, os, secrets, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import quote

root = Path(__file__).resolve().parents[4]
api = root / 'services/central-api'
python = str(api / '.venv/bin/python')
state = json.loads(Path(sys.argv[1]).read_text())
metadata = json.loads(subprocess.check_output(['podman', 'inspect', state['container']], text=True))[0]
assert metadata['Config']['Labels']['io.healthcore.telemetry-validation'] == 'true'
assert not metadata.get('Mounts'), 'No existing volumes may be mounted'
password = state['password']
base = f"postgresql+asyncpg://postgres:{quote(password)}@127.0.0.1:{state['port']}/"
env = dict(os.environ, APP_ENVIRONMENT='test', RAG_ENABLED='false', TELEMETRY_ENABLED='false',
           HC_TELEMETRY_STORAGE_ISOLATED='1', PYTHONPATH=str(api)+os.pathsep+str(api/'tests'),
           DATABASE_URL=base+'telemetry_validation', INVENTORY_TEST_DATABASE_URL=base+'inventory_validation_storage',
           TELEMETRY_STORAGE_TEST_DATABASE_URL=base+'telemetry_storage_upgrade', JWT_SECRET_KEY=secrets.token_urlsafe(48))
for prefix in ['TELEMETRY_', 'TELEMETRY_US_', 'TELEMETRY_UK_']:
    for purpose in ['USER_KEY','SUBJECT_KEY','CLINIC_KEY','CONTEXT_KEY','RESOURCE_KEY']:
        env[prefix+purpose]=secrets.token_urlsafe(48)
env['TELEMETRY_PROCESSING_REGION']=''
if '--full' in sys.argv:
    env['TELEMETRY_ENABLED']='true'
    env['TELEMETRY_PROCESSING_REGION']='US'
    for key in list(env):
        if key.startswith(('TELEMETRY_US_', 'TELEMETRY_UK_')):
            del env[key]

def run(code, child_env=None):
    result = subprocess.run([python, '-c', code], cwd=tempfile.gettempdir(), env=child_env or env, text=True, capture_output=True)
    output = (result.stdout + result.stderr).replace(password, '[REDACTED]')
    with (Path(tempfile.gettempdir()) / 'hc-telemetry-storage-final-run.log').open('a') as log: log.write(output+'\n')
    print(output.strip(), flush=True)
    if result.returncode: raise SystemExit(result.returncode)

prelude = "from app.core.config import Settings; Settings.model_config['env_file']=None; "
migrate = prelude + f"from alembic.config import Config; from alembic import command; c=Config({str(api/'alembic.ini')!r}); c.set_main_option('script_location',{str(api/'alembic')!r}); "
if '--prepared' in sys.argv:
    for database in ['telemetry_validation', 'inventory_validation_storage', 'telemetry_storage_upgrade']:
        run(migrate + "command.upgrade(c,'head')",dict(env, DATABASE_URL=base+database))
if '--prepared' not in sys.argv:
    for database in ['telemetry_validation', 'inventory_validation_storage', 'telemetry_storage_upgrade']:
        child = dict(env, DATABASE_URL=base+database)
        # Never repeat the destructive empty-table roundtrip on a used database.
        check_source = """async def check_empty():
    async with engine.connect() as conn:
        count = await conn.scalar(text("SELECT count(*) FROM information_schema.tables WHERE table_schema='public'"))
        assert count == 0, "Use --prepared for a populated QA database"
    await engine.dispose()
"""
        empty_check = prelude + "import asyncio; from sqlalchemy import text; from app.db.session import engine; " + f"exec({check_source!r}); asyncio.run(check_empty())"
        run(empty_check, child)
        if database == 'telemetry_storage_upgrade':
            run(migrate + "command.upgrade(c,'0013_inventory_flows'); command.upgrade(c,'head'); command.upgrade(c,'head'); command.downgrade(c,'0013_inventory_flows'); command.upgrade(c,'head')",child)
        else:
            run(migrate + "command.upgrade(c,'head')",child)
        run(prelude + "import asyncio; from app.catalogs.seed import seed_catalogs; from app.reference_data.seed import seed_reference_data; from app.db.session import engine; exec(\"async def seed_all():\\n    await seed_catalogs()\\n    await seed_reference_data()\\n    await engine.dispose()\"); asyncio.run(seed_all())",child)
    print('MIGRATIONS PASS: fresh,0013->0014,repeated upgrade,empty isolated downgrade/upgrade; synthetic seeds ready',flush=True)

code = prelude
if '--full' in sys.argv:
    code += "import sqlalchemy.ext.asyncio as sa; from sqlalchemy.pool import NullPool; original=sa.create_async_engine; sa.create_async_engine=lambda *a,**k: original(*a,**dict({'poolclass':NullPool},**k)); "
code += "import pytest; "
paths = [str(api/'tests')] if '--full' in sys.argv else [str(api/'tests/test_telemetry_storage.py'),str(api/'tests/test_telemetry_storage_mapping.py'),str(api/'tests/test_telemetry_storage_integration.py')]
if '--full' not in sys.argv:
    paths += [str(api/'tests/test_telemetry_report.py'), str(api/'tests/test_telemetry_remediation_integration.py'),str(api/'tests/test_supply_telemetry_integration.py'),str(api/'tests/test_supply_outbox_integration.py'),str(api/'tests/test_supply_observations_integration.py')]
xml=str(root/'docs/specs/telemetry-academic-delivery/evidence/backend-tests.xml')
code += f"result=pytest.main(['-q','-p','no:cacheprovider','--junitxml='+{xml!r},*{paths!r}]); import xml.etree.ElementTree as ET; suites=ET.parse({xml!r}).getroot(); skipped=sum(int(s.get('skipped','0')) for s in suites); raise SystemExit(result or bool(skipped))"
run(code)
