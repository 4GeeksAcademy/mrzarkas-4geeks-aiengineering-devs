"""Reproduce0015->head with synthetic existing item/lot/movement; never backfill."""
import json, os, secrets, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4
root=Path(__file__).resolve().parents[4]
api=root/'services/central-api'; python=str(api/'.venv/bin/python')
state=json.loads(Path(sys.argv[1]).read_text()); container=state['container']
assert container.startswith('hc-telemetry-storage-')
metadata=json.loads(subprocess.check_output(['podman','inspect',container],text=True))[0]
assert metadata['Config']['Labels']['io.healthcore.telemetry-validation']=='true' and not metadata.get('Mounts')
name='hc_rem_legacy_'+uuid4().hex
subprocess.run(['podman','exec',container,'createdb','-U','postgres',name],check=True)
env=dict(os.environ,APP_ENVIRONMENT='test',RAG_ENABLED='false',TELEMETRY_ENABLED='false',PYTHONPATH=str(api),
    DATABASE_URL=f"postgresql+asyncpg://postgres:{quote(state['password'])}@127.0.0.1:{state['port']}/{name}",JWT_SECRET_KEY=secrets.token_urlsafe(48))
prelude="from app.core.config import Settings; Settings.model_config['env_file']=None; "
def run(code):
    result=subprocess.run([python,'-c',prelude+code],cwd=tempfile.gettempdir(),env=env,text=True,capture_output=True)
    assert result.returncode==0,'Isolated legacy validation failed; private details withheld'
    return result.stdout.strip()
migration=f"from alembic.config import Config; from alembic import command; c=Config({str(api/'alembic.ini')!r}); c.set_main_option('script_location',{str(api/'alembic')!r}); "
run(migration+"command.upgrade(c,'0015_telemetry_ingestion')")
run("import asyncio; from app.catalogs.seed import seed_catalogs; from app.reference_data.seed import seed_reference_data; from app.db.session import engine; exec('async def seed():\\n    await seed_catalogs()\\n    await seed_reference_data()\\n    await engine.dispose()'); asyncio.run(seed())")
item,lot,movement,actor=[str(uuid4()) for _ in range(4)]
run(f'''import asyncio
from sqlalchemy import text
from app.db.session import engine
async def insert():
    async with engine.begin() as conn:
        await conn.execute(text("INSERT INTO inventory_item(id,title,product_code,unit,uses_lots,pack_size,is_active,created_at,created_by) VALUES(:item,'Synthetic legacy supply',:code,'piece',true,1,true,now(),:actor)"),{{'item':{item!r},'code':'SYN-LEGACY-'+{item!r},'actor':{actor!r}}})
        await conn.execute(text("INSERT INTO inventory_lot(id,item_id,code) VALUES(:lot,:item,'SYN-LEGACY-LOT')"),{{'lot':{lot!r},'item':{item!r}}})
        await conn.execute(text("INSERT INTO inventory_movement(id,item_id,clinic_id,lot_id,kind,delta,unit,pack_size,previous_quantity,result,actor_id,occurred_at) VALUES(:movement,:item,'00000000-0000-0000-0000-000000000101',:lot,'in',5,'piece',1,0,'accepted',:actor,now())"),{{'movement':{movement!r},'item':{item!r},'lot':{lot!r},'actor':{actor!r}}})
    await engine.dispose()
asyncio.run(insert())
''')
run(migration+"command.upgrade(c,'head'); command.upgrade(c,'head')")
result=run(f'''import asyncio,json
from sqlalchemy import text
from app.db.session import engine
async def verify():
    async with engine.connect() as conn:
        row=(await conn.execute(text('SELECT delta,product_category,expiry_date,unit_cost,total_cost,currency,department,vendor_id FROM inventory_movement WHERE id=:id'),{{'id':{movement!r}}})).one()
        assert row[0]==5 and all(value is None for value in row[1:])
        assert (await conn.execute(text('SELECT product_category,expiry_date FROM inventory_item WHERE id=:id'),{{'id':{item!r}}})).one()==(None,None)
        assert await conn.scalar(text('SELECT expiry_date FROM inventory_lot WHERE id=:id'),{{'id':{lot!r}}}) is None
        assert await conn.scalar(text("SELECT count(*) FROM information_schema.columns WHERE table_name='telemetry_events'"))==8
        assert await conn.scalar(text('SELECT count(*) FROM telemetry_supply_outbox'))==0
        assert await conn.scalar(text('SELECT count(*) FROM telemetry_supply_expiry_scan'))==0
        print(json.dumps({{'status':'PASS_POPULATED_LEGACY_UPGRADE','migration':'0015->0018 repeated','preserved_movements':1,'preserved_quantity':5,'invented_category_cost_department_expiry':False,'telemetry_columns':8,'invented_outbox_facts':0,'invented_scan_progress':0}}))
    await engine.dispose()
asyncio.run(verify())
''')
(root/'docs/specs/telemetry-remediation/business-legacy-upgrade.json').write_text(result+'\n')
print(result)
