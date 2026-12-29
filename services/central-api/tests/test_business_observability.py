"""Durable operational metadata is scoped and never proves publication itself."""
import asyncio
from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from healthcore_business_performance import jobs, liveness, orchestration
from healthcore_business_performance.extraction import extract_business_events
from app.reporting.models import PipelineExecution, ReportingRequest
from healthcore_business_performance.observability import (ObservationInvalid, finish_execution, inspect_run, start_execution)
from healthcore_business_performance.transformation import transform_business_metrics
from reporting_test_database import cleanup_reporting_database, fresh_reporting_database
from test_business_liveness import register
from test_business_publication_integration import prepared, publish
from test_business_schema_contract import migrate


def test_metadata_rejects_non_uuid_status_and_free_error_text():
    async def run():
        for call in [start_execution(None, 'not-a-uuid', uuid4(), 'test'),
                     start_execution(None, uuid4(), uuid4(), 'production'),
                     finish_execution(None, uuid4(), uuid4(), 'invented'),
                     finish_execution(None, uuid4(), uuid4(), 'Failed', 'Synthetic private error text')]:
            with pytest.raises(ObservationInvalid, match='^OBSERVATION_INVALID$'):
                await call
    asyncio.run(run())


@pytest.mark.integration
def test_operator_diagnostics_follow_durable_checkpoints_and_survive_restart(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        restarted = None
        try:
            request, _ = await prepared(factory, 'US', 2)
            request = dict(request, run_id=uuid4())
            run_id, prefect_id = request['run_id'], uuid4()
            await register(factory, run_id)
            await start_execution(factory, run_id, prefect_id, 'test')
            info = await inspect_run(factory, run_id, environment='test', country='US')
            assert info['phase'] == 'Requested' and not info['publication_confirmed']
            assert await inspect_run(factory, run_id, environment='test', country='UK') is None
            assert await inspect_run(factory, run_id, environment='development', country='US') is None
            await extract_business_events(factory, **request)
            info = await inspect_run(factory, run_id, environment='test', country='US')
            assert info['phase'] == 'Extracted' and info['records_processed'] == 4
            assert info['records_loaded'] == info['records_staged'] == 0
            await transform_business_metrics(factory, run_id)
            info = await inspect_run(factory, run_id, environment='test', country='US')
            assert info['phase'] == 'Transformed' and info['records_staged'] == 1
            assert not info['publication_confirmed']
            marker = await publish(factory, request)
            await finish_execution(factory, run_id, prefect_id, 'Completed')
            info = await inspect_run(factory, run_id, environment='test', country='US')
            assert info['phase'] == 'Completed' and info['publication_confirmed']
            assert info['records_loaded'] == 1 and info['output_hash'] == marker['output_hash']
            assert set(info) == {'run_id', 'environment', 'country', 'month_start', 'request_status',
                'phase', 'publication_confirmed', 'records_processed', 'records_staged', 'records_loaded',
                'input_hash', 'output_hash', 'generation', 'worker_live', 'lease_until', 'attempts', 'executions',
                'snapshot_hash', 'extraction_version', 'calculation_version', 'heartbeat_at'}
            await engine.dispose()
            restarted = create_async_engine(engine.url)
            recovered = await inspect_run(async_sessionmaker(restarted, expire_on_commit=False), run_id,
                environment='test', country='US')
            assert recovered == info
        finally:
            if restarted is not None:
                await restarted.dispose()
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
def test_external_identity_replay_and_unconfirmed_completion_cannot_forge_report(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        run_id, prefect_id, second = uuid4(), uuid4(), uuid4()
        try:
            await register(factory, run_id)
            await start_execution(factory, run_id, prefect_id, 'test')
            await start_execution(factory, run_id, prefect_id, 'test')
            assert migrate(engine, 'downgrade', '0024_reporting_contract').returncode != 0
            assert migrate(engine, 'upgrade', 'head').returncode == 0
            with pytest.raises(ObservationInvalid):
                await finish_execution(factory, run_id, prefect_id, 'Completed')
            async with factory() as session, session.begin():
                assert await session.scalar(select(func.count()).select_from(PipelineExecution)) == 1
                await session.execute(update(ReportingRequest).where(ReportingRequest.run_id == run_id)
                    .values(status='Failed'))
                # Test-only invalid metadata: diagnostics still require the real marker.
                await session.execute(update(PipelineExecution).values(status='Completed'))
            await register(factory, second)
            with pytest.raises(ObservationInvalid):
                await start_execution(factory, second, prefect_id, 'test')
            with pytest.raises(ObservationInvalid):
                await finish_execution(factory, second, prefect_id, 'Failed', 'ORCHESTRATION_UNAVAILABLE')
            info = await inspect_run(factory, run_id, environment='test', country='US')
            assert info['phase'] == 'Requested' and not info['publication_confirmed']
            assert info['records_loaded'] == 0
            assert info['executions'][0]['status'] == 'Unconfirmed'
            assert info['executions'][0]['error_code'] == 'PUBLICATION_UNCONFIRMED'
            await finish_execution(factory, run_id, prefect_id, 'Failed', 'ORCHESTRATION_UNAVAILABLE')
            assert (await inspect_run(factory, run_id, environment='test', country='US')) == info
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
def test_diagnostics_distinguish_stalled_execution_from_live_worker(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        run_id, token = uuid4(), uuid4()
        try:
            await register(factory, run_id, status='Running', token=token)
            await start_execution(factory, run_id, uuid4(), 'test')
            assert await liveness.renew(factory, run_id, token, 'test', 120)
            live = await inspect_run(factory, run_id, environment='test', country='US')
            assert live['worker_live'] and live['heartbeat_at'] is not None
            async with factory() as session, session.begin():
                await session.execute(update(ReportingRequest).where(ReportingRequest.run_id == run_id)
                    .values(lease_until=func.clock_timestamp() - timedelta(seconds=1)))
            info = await inspect_run(factory, run_id, environment='test', country='US')
            assert not await liveness.renew(factory, run_id, token, 'test', 120)
            assert info['heartbeat_at'] == live['heartbeat_at']
            assert migrate(engine, 'downgrade', '0024_reporting_contract').returncode != 0
            assert not info['worker_live'] and info['executions'][0]['status'] == 'Running'
            assert info['records_loaded'] == 0 and not info['publication_confirmed']
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
def test_real_prefect_cancellation_preserves_durable_correlation(monkeypatch):
    from prefect import settings as ps
    from prefect.testing.utilities import prefect_test_harness

    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        run_id = uuid4()
        started = asyncio.Event()
        task = None
        try:
            await register(factory, run_id)
            async def blocked_extract(*args, **kwargs):
                started.set()
                await asyncio.Event().wait()
            monkeypatch.setattr(orchestration, 'extract_business_events', blocked_extract)
            task = asyncio.create_task(jobs.process_once(factory, 'test', run_id=run_id,
                executor=orchestration.execute))
            await asyncio.wait_for(started.wait(), 20)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            info = await inspect_run(factory, run_id, environment='test', country='US')
            assert info['request_status'] == 'Pending' and not info['worker_live']
            assert not info['publication_confirmed'] and info['records_loaded'] == 0
            assert len(info['executions']) == 1 and info['executions'][0]['status'] == 'Cancelled'
            assert info['executions'][0]['error_code'] == 'WORKER_INTERRUPTED'
        finally:
            if task is not None:
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
            await cleanup_reporting_database(engine)
    with ps.temporary_settings(updates={ps.PREFECT_SERVER_ANALYTICS_ENABLED: False,
            ps.PREFECT_LOGGING_TO_API_ENABLED: False, ps.PREFECT_API_KEY: None,
            ps.PREFECT_RESULTS_PERSIST_BY_DEFAULT: False}):
        with prefect_test_harness():
            asyncio.run(run())
