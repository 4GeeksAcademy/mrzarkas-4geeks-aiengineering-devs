import asyncio, json, os, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import quote
from uuid import UUID

root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'services/central-api'))
state=json.loads(Path(sys.argv[1]).read_text())
result_path=Path(tempfile.gettempdir()) / 'hc-telemetry-storage-e2e-result.json'
result=json.loads(result_path.read_text())
metadata=json.loads(subprocess.check_output(['podman','inspect',state['e2e_containers']['api']],text=True))[0]
assert metadata['Config']['Labels']['io.healthcore.telemetry-validation']=='true'
for value in metadata['Config']['Env']:
    name,_,content=value.partition('=')
    if name.startswith('TELEMETRY_') or name in ['APP_ENVIRONMENT','RAG_ENABLED','JWT_SECRET_KEY']:
        os.environ[name]=content
os.environ['DATABASE_URL']=f"postgresql+asyncpg://postgres:{quote(state['password'])}@127.0.0.1:{state['port']}/telemetry_storage_e2e"
from app.core.config import Settings
Settings.model_config['env_file']=None
from app.telemetry.identity import region_settings
from app.telemetry.inventory_producer import resource_id
from app.db.session import engine
from sqlalchemy import text

async def observe():
    try:
        opaque=resource_id(region_settings(Settings(_env_file=None),'US'),'inventory_item',UUID(result['itemId']))
        async with engine.connect() as connection:
            inventory=(await connection.execute(text("SELECT event_type,tags FROM telemetry_events WHERE tags->>'itemId'=:item AND event_type IN ('inbound_order_completed','outbound_order_completed')"),{'item':opaque})).all()
            assert sorted(r[0] for r in inventory)==['inbound_order_completed','outbound_order_completed']
            for _,tags in inventory:
                assert set(tags)=={'jurisdiction','environment','operationId','movementId','itemId','eventId','schemaVersion'}
                assert tags['jurisdiction']=='US' and tags['environment']=='test'
            technical=[]
            for receipt in result['receipts']:
                for expected in receipt['events']:
                    rows=(await connection.execute(text("SELECT event_type,tags FROM telemetry_events WHERE tags->>'eventId'=:id"),{'id':expected['eventId']})).all()
                    assert len(rows)==1 and rows[0][0]==expected['event_type']
                    assert not {'userId','sessionId','requestId'} & rows[0][1].keys()
                    technical.append(rows[0][0])
            movements=(await connection.execute(text('SELECT kind,delta FROM inventory_movement WHERE item_id=:item'),{'item':UUID(result['itemId'])})).all()
            assert sorted(movements)==[('in',5),('out',-1)]
            assert {'session_started','navigation_viewed'}<=set(technical)
        summary={'inventory_events':[r[0] for r in inventory],'technical_events':technical,'business_movements':2,'business_balance':4,'storage':'VERIFIED via independent PostgreSQL connection','raw_user_or_session_persisted':False}
        result.update(summary);result_path.write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps(summary))
    finally:
        await engine.dispose()
asyncio.run(observe())
