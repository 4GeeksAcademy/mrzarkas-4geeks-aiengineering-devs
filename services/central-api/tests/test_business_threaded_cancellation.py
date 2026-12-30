"""Real Prefect/thread cancellation preserves checkpoints before dispatcher recovery."""
import asyncio
import threading
from datetime import UTC, datetime
from uuid import uuid4

import pytest

from app.reporting.models import ReportingRequest
from healthcore_business_performance import clock, jobs, orchestration
from healthcore_business_performance.publication import read_publication
from healthcore_business_performance.threaded_execution import execute_threaded
from healthcore_business_performance.transformation import load_output
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_liveness import register
from test_business_publication_integration import prepared


@pytest.mark.integration
def test_real_thread_worker_cancels_before_lease_recovery(monkeypatch, tmp_path):
    from prefect.server.api.server import SubprocessASGIServer
    async def run():
        engine, factory=await fresh_reporting_database(monkeypatch)
        try:
            request,_=await prepared(factory,'US',2)
            run_id=uuid4()
            await register(factory,run_id)
            await jobs.register_control(factory,request['control'])
            monkeypatch.setattr(clock,'now',lambda:datetime(2027,3,1,tzinfo=UTC))
            started, stopped=threading.Event(),threading.Event()
            async def blocked(*args,**kwargs):
                started.set()
                try:await asyncio.Event().wait()
                finally:stopped.set()
            monkeypatch.setattr(orchestration,'publish_business_metrics',blocked)
            async def execute(identity):return await execute_threaded(identity,factory)
            work=asyncio.create_task(jobs.process_once(factory,'test',run_id=run_id,executor=execute))
            assert await asyncio.to_thread(started.wait,30)
            work.cancel()
            with pytest.raises(asyncio.CancelledError):await work
            assert stopped.is_set() and await read_publication(factory,run_id) is None
            assert (await load_output(factory,run_id))['reference']['status']=='Transformed'
            async with factory() as session:
                row=await session.get(ReportingRequest,run_id)
                assert row.status=='Pending' and row.error_code=='WORKER_INTERRUPTED' and row.worker_token is None
        finally:
            await cleanup_reporting_database(engine)
    monkeypatch.setenv('BPP_CACHE_DIRECTORY',str(tmp_path/'cache'))
    monkeypatch.setenv('PREFECT_HOME',str(tmp_path/'prefect'))
    try:asyncio.run(run())
    finally:SubprocessASGIServer().stop()
