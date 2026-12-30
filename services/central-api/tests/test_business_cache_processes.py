"""Real cache reuse across independent Python processes and ephemeral Prefect servers."""
import asyncio
import json
import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from healthcore_business_performance.computation_cache import cache_key_fn, input_identity
from healthcore_business_performance.extraction import load_snapshot
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_liveness import register
from test_business_publication_integration import prepared, repack


@pytest.mark.integration
def test_cache_survives_new_process_new_run_and_expiration(monkeypatch, tmp_path):
    async def run():
        engine, factory=await fresh_reporting_database(monkeypatch)
        try:
            first,_=await prepared(factory,'US',2)
            second=await repack(factory,first)
            # A prior failed publication may retain a verified transformation.
            # The probe itself never changes business rows or execution status.
            await register(factory,first['run_id'],status='Failed')
            await register(factory,second['run_id'])
            cache_root=tmp_path/'cache'
            async def probe(request, ordinal, forbid=False):
                code="""from app.core.config import Settings
Settings.model_config['env_file']=None
import asyncio,json
from uuid import UUID
from prefect import flow
from app.db.session import SessionLocal,engine
from healthcore_business_performance import orchestration
from healthcore_business_performance.extraction import load_snapshot
from healthcore_business_performance.computation_cache import input_identity,validate_pack
@flow(name='synthetic-persisted-cache-probe',persist_result=False,log_prints=False)
async def run(run_id):
 snapshot=await load_snapshot(SessionLocal,run_id)
 state=await orchestration.cached_calculation(input_identity(snapshot))(run_id,input_identity(snapshot),return_state=True)
 value=await state.result()
 validate_pack(snapshot,value)
 return dict(state=state.name,output_hash=value['output_hash'])
"""
                if forbid:
                    code+="def forbidden(snapshot):\n raise AssertionError('Calculation must be cached')\norchestration.calculate_metrics=forbidden\n"
                code+="async def main():\n try:\n  return await run(UUID("+repr(str(request['run_id']))+"))\n finally:\n  await engine.dispose()\ntry:\n value=asyncio.run(main())\n print(json.dumps(value))\nfinally:\n from prefect.server.api.server import SubprocessASGIServer\n SubprocessASGIServer().stop()\n"
                env=dict(os.environ,DATABASE_URL=engine.url.render_as_string(hide_password=False),
                    BPP_CACHE_DIRECTORY=str(cache_root),PREFECT_HOME=str(tmp_path/('prefect-'+str(ordinal))),
                    PREFECT_API_URL='',PREFECT_API_KEY='',PREFECT_SERVER_ANALYTICS_ENABLED='false',
                    PREFECT_LOGGING_TO_API_ENABLED='false',PREFECT_RESULTS_PERSIST_BY_DEFAULT='false')
                result=await asyncio.to_thread(subprocess.run,[sys.executable,'-c',code],cwd=tmp_path,
                    env=env,capture_output=True,text=True,timeout=120)
                assert result.returncode==0, 'Isolated persistent-cache probe failed'
                return json.loads(result.stdout.strip().splitlines()[-1])
            a=await probe(first,1)
            b=await probe(second,2,forbid=True)
            assert a['state']=='Completed' and b['state']=='Cached' and a['output_hash']==b['output_hash']
            assert first['run_id'] != second['run_id']
            snapshot=await load_snapshot(factory,second['run_id'])
            index=cache_root/'test/US/keys'/cache_key_fn(None,{'identity':input_identity(snapshot)})
            metadata=json.loads(index.read_text())
            remaining=(datetime.fromisoformat(metadata['expiration'])-datetime.now(UTC)).total_seconds()
            assert 3000<remaining<=3600
            metadata['expiration']=(datetime.now(UTC)-timedelta(seconds=1)).isoformat()
            index.write_text(json.dumps(metadata))
            expired=await probe(second,3)
            assert expired['state']=='Completed' and expired['output_hash']==a['output_hash']
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())
