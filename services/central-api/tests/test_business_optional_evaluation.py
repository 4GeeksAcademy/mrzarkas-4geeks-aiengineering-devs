"""Secondary Prefect failures cannot invalidate committed business publications."""
import asyncio
from datetime import UTC, date, datetime
from uuid import UUID

import pytest
from prefect import task
from sqlalchemy import select

from app.reporting.models import PipelineExecution
from healthcore_business_performance import cli, clock, jobs, orchestration
from healthcore_business_performance.observability import read_diagnostics
from healthcore_business_performance.publication import read_publication
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_publication_integration import prepared
from test_business_subflows import local_test


@pytest.mark.integration
def test_optional_failure_is_durable_and_flow_cli_remain_successful(monkeypatch, tmp_path):
    @task(name='synthetic-failed-evaluation', persist_result=False, retries=0)
    async def fail(run_id):
        raise PermissionError('SYNTHETIC_EVALUATION_FAILURE')

    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, _ = await prepared(factory,'US',2)
            await jobs.register_control(factory,request['control'])
            monkeypatch.setattr(clock,'now',lambda:datetime(2027,3,1,tzinfo=UTC))
            monkeypatch.setattr(orchestration,'evaluation_snapshot_task',fail)
            code, value = await cli.run(factory,'test','US',month_start=date(2027,2,1),key='optional-failure')
            assert code==0 and value['status']=='Completed'
            run_id=UUID(value['run_id'])
            marker=await read_publication(factory,run_id)
            assert marker is not None
            diagnostics=await read_diagnostics(factory,run_id,environment='test',country='US')
            secondary=next(row for row in diagnostics if row['task_name']=='evaluate-business-publication')
            assert secondary['status']=='Failed' and secondary['error_code']=='EVALUATION_FAILED'
            async with factory() as session:
                assert (await session.scalar(select(PipelineExecution).where(PipelineExecution.run_id==run_id))).status=='Completed'
            assert (await orchestration.execute(run_id))['status']=='Completed'
            assert await read_publication(factory,run_id)==marker
            assert len([row for row in await read_diagnostics(factory,run_id,environment='test',country='US')
                        if row['task_name']=='evaluate-business-publication'])==2
        finally:
            await cleanup_reporting_database(engine)
    monkeypatch.setenv('BPP_CACHE_DIRECTORY',str(tmp_path))
    local_test(run)
