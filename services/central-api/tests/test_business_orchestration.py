"""Calendar semantics plus real local Prefect/PostgreSQL durable execution."""
import asyncio
import json
from datetime import UTC, date, datetime, timedelta

import pytest

from healthcore_business_performance.calendar import HOLIDAYS, monthly_deadlines
from healthcore_business_performance.scheduler import CalendarUnavailable, CRON, scheduled_windows


async def subflow_tree(client, parent_id):
    from prefect.client.schemas.filters import (FlowRunFilter, FlowRunFilterParentTaskRunId,
        TaskRunFilter, TaskRunFilterFlowRunId)
    parents = await client.read_task_runs(task_run_filter=TaskRunFilter(
        flow_run_id=TaskRunFilterFlowRunId(any_=[parent_id])))
    children = await client.read_flow_runs(flow_run_filter=FlowRunFilter(
        parent_task_run_id=FlowRunFilterParentTaskRunId(any_=[row.id for row in parents])))
    tasks = await client.read_task_runs(task_run_filter=TaskRunFilter(
        flow_run_id=TaskRunFilterFlowRunId(any_=[row.id for row in children])))
    # Preserve assertions about the Part3 subflow/core-ETL tree. The additional
    # calculation and optional parent task have independent acceptance tests.
    parent_ids = {row.parent_task_run_id for row in children}
    parents = [row for row in parents if row.id in parent_ids]
    tasks = [row for row in tasks if row.name.startswith(
        ('extract-business-events', 'transform-business-metrics', 'load-business-metrics'))]
    return parents, children, tasks


def test_ratified_calendar_and_two_month_reopening():
    from pathlib import Path
    from cronsim import CronSim
    reference = json.loads((Path(__file__).resolve().parents[3]/'docs/specs/business-performance-pipeline/calendar-reference-2027.json').read_text())
    for country, key in [('US','US_federal_observed'),('UK','UK_england_wales')]:
        assert HOLIDAYS[country] == {date.fromisoformat(row['date']) for row in reference['calendars'][key]}
    assert scheduled_windows(datetime(2027,1,1,0,15,tzinfo=UTC)) == ()
    assert scheduled_windows(datetime(2027,2,1,0,14,tzinfo=UTC)) == ()
    assert scheduled_windows(datetime(2027,2,1,0,15,tzinfo=UTC)) == ((date(2027,1,1),date(2027,2,1)),)
    assert scheduled_windows(datetime(2027,5,20,tzinfo=UTC)) == (
        (date(2027,4,1),date(2027,5,1)),(date(2027,3,1),date(2027,4,1)))
    assert next(iter(CronSim(CRON, datetime(2027,4,30,tzinfo=UTC)))) == datetime(2027,5,1,0,15,tzinfo=UTC)
    deadlines = monthly_deadlines(date(2027,5,1))
    assert deadlines['regional'] == {'US':datetime(2027,5,3,9,tzinfo=UTC),'UK':datetime(2027,5,4,9,tzinfo=UTC)}
    assert deadlines['global_deadline'] == datetime(2027,5,3,9,tzinfo=UTC)
    assert monthly_deadlines(date(2027,1,1))['global_deadline'] == datetime(2027,1,4,9,tzinfo=UTC)


@pytest.mark.parametrize('year',[2026,2028])
def test_missing_calendar_has_no_fallback(year):
    with pytest.raises(CalendarUnavailable):scheduled_windows(datetime(year,2,1,tzinfo=UTC))


def test_scheduler_requires_aware_clock_and_uses_utc():
    from datetime import timezone
    with pytest.raises(ValueError):scheduled_windows(datetime(2027,2,1))
    assert scheduled_windows(datetime(2027,2,1,1,15,tzinfo=timezone(timedelta(hours=1)))) == ((date(2027,1,1),date(2027,2,1)),)


@pytest.mark.integration
def test_real_prefect_tasks_replay_incomplete_and_regional_scheduler(monkeypatch):
    from prefect import settings as ps
    from prefect.client.orchestration import get_client
    from prefect.client.schemas.filters import TaskRunFilter, TaskRunFilterFlowRunId
    from prefect.testing.utilities import prefect_test_harness
    from sqlalchemy import select
    from sqlalchemy.engine import make_url
    from sqlalchemy.ext.asyncio import async_sessionmaker,create_async_engine
    from sqlalchemy.pool import AsyncAdaptedQueuePool
    from app.db import session as database
    from healthcore_business_performance import clock, jobs
    from app.reporting.models import ReportingRequest
    from healthcore_business_performance.orchestration import business_performance_flow,execute
    from healthcore_business_performance import orchestration
    from healthcore_business_performance.publication import read_publication
    from healthcore_business_performance.observability import inspect_run
    from healthcore_business_performance.scheduler import enqueue_monthly
    from test_business_publication_integration import prepared
    from test_telemetry_storage_integration import connection,isolated_url

    async def run():
        previous,_,_ = connection(monkeypatch)
        await previous.dispose()
        # Separate fresh QA database: legacy monthly tests rely on empty source windows.
        engine = create_async_engine(make_url(isolated_url()).set(database='orchestration_validation'),
            poolclass=AsyncAdaptedQueuePool,pool_pre_ping=True)
        factory = async_sessionmaker(engine,expire_on_commit=False)
        monkeypatch.setattr(database,'SessionLocal',factory)
        now = datetime(2027,10,1,0,15,tzinfo=UTC)
        monkeypatch.setattr(clock,'now',lambda:now)
        try:
            valid,_ = await prepared(factory,'US',9)
            await jobs.register_control(factory,valid['control'])
            first,second = await asyncio.gather(enqueue_monthly(factory,'test','US',now),enqueue_monthly(factory,'test','US',now))
            assert first == second and len(first) == 2
            async with factory() as session:
                rows = (await session.scalars(select(ReportingRequest).where(ReportingRequest.run_id.in_(first)))).all()
            assert {row.month_start for row in rows} == {date(2027,8,1),date(2027,9,1)}
            assert all(row.mode=='scheduled' for row in rows)
            valid_id = next(row.run_id for row in rows if row.month_start.month==9)
            invalid_id = next(row.run_id for row in rows if row.month_start.month==8)
            original_extract = orchestration.extract_business_events
            extract_calls = []
            async def transient_extract(*args,**kwargs):
                extract_calls.append(kwargs['run_id'])
                if len(extract_calls)==1:raise TimeoutError('Synthetic transient fault')
                return await original_extract(*args,**kwargs)
            original_publish = orchestration.publish_business_metrics
            async def lost_ack(*args,**kwargs):
                await original_publish(*args,**kwargs)
                raise RuntimeError('Synthetic lost commit ACK')
            monkeypatch.setattr(orchestration,'extract_business_events',transient_extract)
            monkeypatch.setattr(orchestration,'publish_business_metrics',lost_ack)
            # The ordinary manual dispatcher must not bypass Prefect for scheduled jobs.
            assert not await jobs.process_once(factory,'test',run_id=valid_id)
            states = []
            async def executor(run_id):
                state = await business_performance_flow(run_id,return_state=True)
                states.append(state)
                return await state.result(raise_on_failure=False)
            assert await jobs.process_once(factory,'test',run_id=valid_id,executor=executor)
            assert states[-1].is_completed()
            async with get_client() as client:
                parents,children,tasks = await subflow_tree(client,states[-1].state_details.flow_run_id)
            assert len(parents)==len(children)==3 and all(row.state.is_completed() for row in children)
            for name in ('business-extract-subflow','business-transform-subflow','business-load-subflow'):
                assert sum(row.name.startswith(name) for row in parents)==1
            assert len(tasks)==3 and all(row.state.is_completed() for row in tasks)
            for name in ('extract-business-events','transform-business-metrics','load-business-metrics'):
                assert sum(row.name.startswith(name) for row in tasks)==1
            assert len(extract_calls)==2
            marker = await read_publication(factory,valid_id)
            assert marker is not None and marker['rows_loaded']==1
            observed = await inspect_run(factory,valid_id,environment='test',country='US')
            assert observed['phase']=='Completed' and observed['publication_confirmed']
            assert observed['records_loaded']==1 and observed['records_processed']==4
            assert len(observed['executions'])==1
            assert observed['executions'][0]['prefect_flow_run_id']==str(states[-1].state_details.flow_run_id)
            assert observed['executions'][0]['status']=='Completed'
            replay = await execute(valid_id)
            assert replay['status']=='Completed' and await read_publication(factory,valid_id)==marker
            observed = await inspect_run(factory,valid_id,environment='test',country='US')
            assert len(observed['executions'])==2 and all(row['status']=='Completed' for row in observed['executions'])
            assert observed['generation']==marker['generation']
            assert await jobs.process_once(factory,'test',run_id=invalid_id,executor=executor)
            assert states[-1].is_failed()
            assert len(extract_calls)==3  # No retry for missing source control.
            async with factory() as session:
                valid_row = await session.get(ReportingRequest,valid_id)
                invalid_row = await session.get(ReportingRequest,invalid_id)
                assert valid_row.status=='Completed' and valid_row.records_loaded==1
                assert invalid_row.status=='Incomplete' and invalid_row.error_code=='SOURCE_INCOMPLETE'
            assert await read_publication(factory,invalid_id) is None
            observed = await inspect_run(factory,invalid_id,environment='test',country='US')
            assert observed['phase']=='Incomplete' and not observed['publication_confirmed']
            assert observed['executions'][0]['status']=='Incomplete'
            assert observed['executions'][0]['error_code']=='SOURCE_INCOMPLETE'
            assert await enqueue_monthly(factory,'test','US',now)==first
            assert not await jobs.process_once(factory,'test',run_id=valid_id,executor=executor)
        finally:
            await engine.dispose()
    with ps.temporary_settings(updates={ps.PREFECT_SERVER_ANALYTICS_ENABLED:False,ps.PREFECT_LOGGING_TO_API_ENABLED:False,
            ps.PREFECT_API_KEY:None,ps.PREFECT_RESULTS_PERSIST_BY_DEFAULT:False}):
        with prefect_test_harness():asyncio.run(run())


def test_cloud_configuration_is_rejected_before_flow(monkeypatch):
    from prefect import settings as ps
    from healthcore_business_performance.orchestration import execute
    with ps.temporary_settings(updates={ps.PREFECT_API_URL:'https://api.prefect.cloud/api',ps.PREFECT_API_KEY:None,
            ps.PREFECT_SERVER_ANALYTICS_ENABLED:False,ps.PREFECT_LOGGING_TO_API_ENABLED:False}):
        with pytest.raises(RuntimeError,match='LOCAL_PREFECT_REQUIRED'):
            asyncio.run(execute(__import__('uuid').uuid4()))


@pytest.mark.integration
def test_manual_window_excludes_schedule_and_completion_requires_marker(monkeypatch):
    from uuid import uuid4
    from sqlalchemy import func,select
    from sqlalchemy.engine import make_url
    from sqlalchemy.ext.asyncio import async_sessionmaker,create_async_engine
    from sqlalchemy.pool import AsyncAdaptedQueuePool
    from healthcore_business_performance import jobs
    from app.reporting.models import ReportingRequest
    from healthcore_business_performance.publication import read_publication
    from healthcore_business_performance.scheduler import enqueue_monthly
    from test_telemetry_storage_integration import isolated_url

    async def run():
        engine = create_async_engine(make_url(isolated_url()).set(database='orchestration_validation'),
            poolclass=AsyncAdaptedQueuePool)
        factory = async_sessionmaker(engine,expire_on_commit=False)
        run_id = uuid4()
        now = datetime(2027,5,1,0,15,tzinfo=UTC)
        try:
            async with factory() as session,session.begin():
                session.add(ReportingRequest(run_id=run_id,key_hash=uuid4().hex,parameter_hash=uuid4().hex,
                    environment='test',country='US',month_start=date(2027,4,1),month_end=date(2027,5,1),
                    mode='manual',status='Pending',created_at=func.clock_timestamp(),next_attempt_at=func.clock_timestamp(),
                    attempts=2,records_processed=0,records_loaded=0))
            scheduled = await enqueue_monthly(factory,'test','US',now)
            assert len(scheduled)==1
            async with factory() as session:
                assert (await session.get(ReportingRequest,scheduled[0])).month_start==date(2027,3,1)
            async def incorrect_executor(_):
                return dict(status='Completed',error_code=None,records_processed=4,records_loaded=1)
            assert await jobs.process_once(factory,'test',run_id=run_id,executor=incorrect_executor)
            async with factory() as session:
                row = await session.get(ReportingRequest,run_id)
                assert row.status=='Failed' and row.error_code=='RUN_FAILED' and row.records_loaded==0
            assert await read_publication(factory,run_id) is None
            resumed = await enqueue_monthly(factory,'test','US',now)
            assert len(resumed)==2 and scheduled[0] in resumed
            async with factory() as session:
                assert all(row.mode=='scheduled' for row in (await session.scalars(select(ReportingRequest)
                    .where(ReportingRequest.run_id.in_(resumed)))).all())
        finally:
            await engine.dispose()
    asyncio.run(run())
