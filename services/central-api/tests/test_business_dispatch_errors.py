"""Durable dispatcher retries are selective as well as Prefect task retries."""
import asyncio
from uuid import uuid4

import pytest

from app.reporting.models import ReportingRequest
from healthcore_business_performance import jobs
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_liveness import register


@pytest.mark.integration
@pytest.mark.parametrize('kind,status', [(ValueError,'Failed'), (TimeoutError,'Pending')])
def test_dispatcher_preserves_failure_category(monkeypatch, kind, status):
    async def run():
        engine, factory=await fresh_reporting_database(monkeypatch)
        try:
            run_id=uuid4()
            await register(factory,run_id)
            async def fail(_):
                raise kind('SYNTHETIC_FAILURE')
            assert await jobs.process_once(factory,'test',run_id=run_id,executor=fail)
            async with factory() as session:
                row=await session.get(ReportingRequest,run_id)
                assert row.status==status and row.attempts==1
                assert row.error_code==('RUN_FAILED' if status=='Failed' else 'STORAGE_UNAVAILABLE')
            if status=='Failed':
                assert not await jobs.process_once(factory,'test',run_id=run_id,executor=fail)
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())
