"""The additive diagnostic migration preserves existing data and refuses lossy rollback."""
import asyncio
import os
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import func, select, text

from app.reporting.models import PipelineExecution, PipelineExecutionDiagnostic
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_liveness import register


@pytest.mark.integration
def test_new_schema_and_populated_downgrade_guard(monkeypatch):
    async def run():
        engine, factory=await fresh_reporting_database(monkeypatch)
        try:
            async with factory() as session:
                fields=(await session.execute(text("SELECT column_name,data_type FROM information_schema.columns "
                    "WHERE table_schema='reporting' AND table_name='pipeline_execution_diagnostics' ORDER BY ordinal_position"))).all()
            assert [row[0] for row in fields]==['prefect_flow_run_id','task_name','status','error_code','cache_hit','origin','observed_at']
            run_id, execution=uuid4(),uuid4()
            await register(factory,run_id)
            async with factory() as session,session.begin():
                session.add(PipelineExecution(prefect_flow_run_id=execution,run_id=run_id,attempt=1,
                    started_at=datetime.now(UTC),status='Running'))
                await session.flush()
                session.add(PipelineExecutionDiagnostic(prefect_flow_run_id=execution,
                    task_name='evaluate-business-publication',status='Failed',error_code='EVALUATION_FAILED',
                    origin='API',observed_at=func.clock_timestamp()))
            api=Path(__file__).resolve().parents[1]
            code=("from app.core.config import Settings; Settings.model_config['env_file']=None; "
                  "from alembic.config import Config; from alembic import command; c=Config("+repr(str(api/'alembic.ini'))+
                  "); c.set_main_option('script_location',"+repr(str(api/'alembic'))+"); command.downgrade(c,'0025_pipeline_executions')")
            result=await asyncio.to_thread(subprocess.run,[sys.executable,'-c',code],cwd=tempfile.gettempdir(),
                env=dict(os.environ,DATABASE_URL=engine.url.render_as_string(hide_password=False)),capture_output=True,text=True)
            assert result.returncode != 0 and 'Diagnostic downgrade requires empty synthetic QA table' in result.stderr
            async with factory() as session:
                assert len((await session.scalars(select(PipelineExecutionDiagnostic))).all())==1
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())
