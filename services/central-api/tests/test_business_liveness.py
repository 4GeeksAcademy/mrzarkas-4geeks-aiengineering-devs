"""Worker liveness and cancellation against disposable synthetic PostgreSQL."""
import asyncio
from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy import func, select, update

from healthcore_business_performance import clock, jobs, liveness
from healthcore_business_performance.extraction import extract_business_events, load_snapshot
from app.reporting.models import ReportingRequest
from healthcore_business_performance.publication import read_publication
from healthcore_business_performance.transformation import load_output, transform_business_metrics
from reporting_test_database import cleanup_reporting_database, fresh_reporting_database
from test_business_publication_integration import prepared, publish


async def register(factory, run_id, *, status='Pending', token=None, seconds=120):
    async with factory() as session, session.begin():
        session.add(ReportingRequest(run_id=run_id, key_hash=uuid4().hex,
            parameter_hash=uuid4().hex, environment='test', country='US',
            month_start=date(2027, 2, 1), month_end=date(2027, 3, 1), mode='manual',
            status=status, worker_token=token,
            lease_until=func.clock_timestamp() + timedelta(seconds=seconds) if token else None,
            created_at=func.clock_timestamp(), next_attempt_at=func.clock_timestamp(),
            attempts=0, records_processed=0, records_loaded=0))


@pytest.mark.integration
def test_renewal_cas_rejects_wrong_scope_token_expiry_and_terminal_state(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        run_id, token = uuid4(), uuid4()
        try:
            await register(factory, run_id, status='Running', token=token)
            async with factory() as session:
                original = (await session.get(ReportingRequest, run_id)).lease_until
            assert not await liveness.renew(factory, run_id, uuid4(), 'test', 600)
            assert not await liveness.renew(factory, run_id, token, 'development', 600)
            assert await liveness.renew(factory, run_id, token, 'test', 600)
            async with factory() as session, session.begin():
                row = await session.get(ReportingRequest, run_id)
                assert row.lease_until > original
                row.lease_until = func.clock_timestamp() - timedelta(seconds=1)
            assert not await liveness.renew(factory, run_id, token, 'test', 600)
            started = []
            async def work():
                started.append(True)
            with pytest.raises(liveness.WorkerLeaseLost, match='^WORKER_LEASE_LOST$'):
                await liveness.run_reserved(factory, run_id, token, 'test', 600, work)
            assert not started
            async with factory() as session, session.begin():
                row = await session.get(ReportingRequest, run_id)
                row.status = 'Completed'
                row.lease_until = func.clock_timestamp() + timedelta(seconds=600)
            assert not await liveness.renew(factory, run_id, token, 'test', 600)
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
def test_active_work_remains_exclusive_after_original_lease_deadline(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        run_id, token = uuid4(), uuid4()
        monkeypatch.setattr(liveness, 'HEARTBEAT_SECONDS', .05)
        try:
            await register(factory, run_id, status='Running', token=token, seconds=1)
            async def work():
                await asyncio.sleep(1.1)
                assert not await jobs.process_once(factory, 'test', run_id=run_id)
                return 'still-owned'
            assert await liveness.run_reserved(factory, run_id, token, 'test', 1, work) == 'still-owned'
            async with factory() as session:
                row = await session.get(ReportingRequest, run_id)
                assert row.worker_token == token and row.attempts == 0
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
@pytest.mark.parametrize('checkpoint', ['Extracted', 'Transformed', 'Completed'])
def test_cancelled_dispatch_recovers_durable_checkpoint_without_duplicate_publication(monkeypatch, checkpoint):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        waiting, stopped = asyncio.Event(), asyncio.Event()
        task = None
        try:
            request, _ = await prepared(factory, 'US', 2)
            request = dict(request, run_id=uuid4())
            run_id = request['run_id']
            await register(factory, run_id)
            await jobs.register_control(factory, request['control'])
            monkeypatch.setattr(clock, 'now', lambda: datetime(2027, 3, 1, tzinfo=UTC))
            async def executor(_):
                await extract_business_events(factory, **request)
                if checkpoint != 'Extracted':
                    await transform_business_metrics(factory, run_id)
                if checkpoint == 'Completed':
                    await publish(factory, request)
                waiting.set()
                try:
                    await asyncio.Event().wait()
                finally:
                    stopped.set()
            task = asyncio.create_task(jobs.process_once(factory, 'test', run_id=run_id, executor=executor))
            await asyncio.wait_for(waiting.wait(), 10)
            snapshot = await load_snapshot(factory, run_id)
            output = await load_output(factory, run_id) if checkpoint != 'Extracted' else None
            marker = await read_publication(factory, run_id)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            assert stopped.is_set()
            async with factory() as session:
                row = await session.get(ReportingRequest, run_id)
                assert row.worker_token is None and row.lease_until is None
                assert row.status == ('Completed' if marker else 'Pending')
                assert row.error_code == (None if marker else 'WORKER_INTERRUPTED')
            assert await jobs.process_once(factory, 'test', run_id=run_id) == (marker is None)
            recovered = await read_publication(factory, run_id)
            assert recovered is not None
            if marker:
                assert recovered == marker
            assert await load_snapshot(factory, run_id) == snapshot
            if output:
                assert await load_output(factory, run_id) == output
            assert not await jobs.process_once(factory, 'test', run_id=run_id)
            assert await read_publication(factory, run_id) == recovered
        finally:
            if task is not None:
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
@pytest.mark.parametrize('fault', ['stolen', 'storage', 'timeout'])
def test_failed_renewal_stops_work_and_never_overwrites_new_owner(monkeypatch, fault):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        run_id, replacement = uuid4(), uuid4()
        started = asyncio.Event()
        stopped = asyncio.Event()
        monkeypatch.setattr(liveness, 'HEARTBEAT_SECONDS', .01)
        monkeypatch.setattr(liveness, 'RENEWAL_TIMEOUT_SECONDS', 1)
        original = liveness.renew
        calls = []
        async def renewing(*args):
            calls.append(True)
            if len(calls) > 1:
                await started.wait()  # Inject the fault only after cooperative work is running.
                if fault == 'timeout':
                    await asyncio.Event().wait()
                if fault == 'storage':
                    raise RuntimeError('Synthetic private DB error must not escape')
                async with factory() as session, session.begin():
                    await session.execute(update(ReportingRequest).where(ReportingRequest.run_id == run_id)
                        .values(worker_token=replacement))
            return await original(*args)
        monkeypatch.setattr(liveness, 'renew', renewing)
        async def executor(_):
            started.set()
            try:
                await asyncio.Event().wait()
            finally:
                stopped.set()
        try:
            await register(factory, run_id)
            assert await asyncio.wait_for(jobs.process_once(factory, 'test', run_id=run_id, executor=executor), 5)
            assert stopped.is_set() and len(calls) == 2
            assert await read_publication(factory, run_id) is None
            async with factory() as session:
                row = await session.get(ReportingRequest, run_id)
                assert row.records_loaded == 0
                if fault == 'stolen':
                    assert row.worker_token == replacement and row.status == 'Running'
                else:
                    assert row.status == 'Pending' and row.error_code == 'WORKER_INTERRUPTED'
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
def test_cancellation_at_retry_limit_becomes_terminal_and_releases_window(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        run_id = uuid4()
        waiting = asyncio.Event()
        task = None
        try:
            await register(factory, run_id)
            async with factory() as session, session.begin():
                await session.execute(update(ReportingRequest).where(ReportingRequest.run_id == run_id)
                    .values(attempts=2))
            async def executor(_):
                waiting.set()
                await asyncio.Event().wait()
            task = asyncio.create_task(jobs.process_once(factory, 'test', run_id=run_id, executor=executor))
            await asyncio.wait_for(waiting.wait(), 5)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            async with factory() as session:
                row = await session.get(ReportingRequest, run_id)
                assert row.status == 'Failed' and row.error_code == 'RETRIES_EXHAUSTED'
                assert row.attempts == 3 and row.finished_at is not None
                assert row.worker_token is None and row.lease_until is None
            assert not await jobs.process_once(factory, 'test', run_id=run_id)
            # The partial unique index allows a new supervised request for that window.
            await register(factory, uuid4())
            assert await read_publication(factory, run_id) is None
        finally:
            if task is not None:
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
            await cleanup_reporting_database(engine)
    asyncio.run(run())
