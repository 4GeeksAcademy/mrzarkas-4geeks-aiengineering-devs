"""Prefect tasks pass UUID references only; PostgreSQL owns business completion."""
import asyncio
from datetime import UTC, datetime
from urllib.parse import urlsplit
from uuid import UUID

from prefect import flow, task
from prefect.cache_policies import NO_CACHE
from prefect.context import get_run_context
from prefect.settings import get_current_settings
from prefect.states import Failed
from sqlalchemy.engine import make_url

from app.core.config import get_settings
from app.db import session as database
from healthcore_business_performance import clock, jobs
from healthcore_business_performance.extraction import extract_business_events
from healthcore_business_performance.metrics import MetricsInvalid
from app.reporting.models import ReportingRequest
from healthcore_business_performance.observability import finish_execution, start_execution
from healthcore_business_performance.publication import PublicationConflict, publish_business_metrics, read_publication
from healthcore_business_performance.transformation import transform_business_metrics


class PipelineIncomplete(Exception):
    def __init__(self, code, processed=0):
        super().__init__(code)
        self.code, self.processed = code, processed


def require_local_runtime():
    settings = get_current_settings()
    url = urlsplit(settings.api.url or '')
    if settings.api.key or (settings.api.url and (url.scheme != 'http' or url.hostname not in ('127.0.0.1', 'localhost', '::1'))):
        raise RuntimeError('LOCAL_PREFECT_REQUIRED')
    if settings.server.analytics_enabled or settings.logging.to_api.enabled:
        raise RuntimeError('PRIVATE_PREFECT_SETTINGS_REQUIRED')
    application = get_settings()
    if (application.app_environment not in ('development', 'test') or database.SessionLocal is None
            or not application.database_url
            or make_url(application.require_database_url()).host not in ('127.0.0.1', 'localhost', '::1')):
        raise RuntimeError('SYNTHETIC_RUNTIME_REQUIRED')
    return database.SessionLocal


async def request(run_id):
    factory = require_local_runtime()
    try:
        async with factory() as session:
            row = await session.get(ReportingRequest, run_id)
            if row is None or row.environment != get_settings().app_environment:
                raise PipelineIncomplete('SOURCE_OR_WINDOW_CONFLICT')
            return factory, row
    except PipelineIncomplete:
        raise
    except Exception:
        raise RuntimeError('REQUEST_UNAVAILABLE') from None


async def retry_transient(task, task_run, state):
    try:
        await state.result()
    except PipelineIncomplete:
        return False
    except Exception:
        return True
    return False


TASK_OPTIONS = dict(persist_result=False, cache_policy=NO_CACHE, log_prints=False,
    retries=2, retry_delay_seconds=[1, 5], retry_condition_fn=retry_transient)


@task(name='extract-business-events', timeout_seconds=60, **TASK_OPTIONS)
async def extract_task(run_id: UUID):
    factory, row = await request(run_id)
    try:
        control = await jobs.get_control(factory, row.environment, row.country, row.month_start)
        if row.mode == 'backfill' and (control is None or control.manual_backfill_digest is None):
            raise PipelineIncomplete('BACKFILL_CONTROL_MISSING')
        value = await extract_business_events(factory, run_id=run_id, environment=row.environment,
            country=row.country, month_start=datetime(row.month_start.year, row.month_start.month, 1, tzinfo=UTC),
            control=control, evaluated_at=clock.now())
        if value['status'] != 'Extracted':
            raise PipelineIncomplete('SOURCE_INCOMPLETE', value['records_processed'])
        return value['records_processed']
    except PipelineIncomplete:
        raise
    except Exception:
        raise RuntimeError('EXTRACTION_UNAVAILABLE') from None


@task(name='transform-business-metrics', timeout_seconds=30, **TASK_OPTIONS)
async def transform_task(run_id: UUID):
    factory, _ = await request(run_id)
    try:
        await transform_business_metrics(factory, run_id)
        return str(run_id)
    except MetricsInvalid:
        raise PipelineIncomplete('SOURCE_OR_WINDOW_CONFLICT') from None
    except Exception:
        raise RuntimeError('TRANSFORMATION_UNAVAILABLE') from None


@task(name='load-business-metrics', timeout_seconds=60, **TASK_OPTIONS)
async def load_task(run_id: UUID):
    factory, _ = await request(run_id)
    try:
        await publish_business_metrics(factory, run_id, evaluated_at=clock.now())
        marker = await read_publication(factory, run_id)
        if marker is None:
            raise RuntimeError('PUBLICATION_UNCONFIRMED')
        return marker['rows_loaded']
    except PublicationConflict:
        raise PipelineIncomplete('SOURCE_OR_WINDOW_CONFLICT') from None
    except Exception:
        # Resolve ambiguous commit ACK before exposing any failure.
        marker = await read_publication(factory, run_id)
        if marker is not None:
            return marker['rows_loaded']
        raise RuntimeError('PUBLICATION_UNAVAILABLE') from None


async def _stage(task_function, run_id):
    try:
        return await task_function(run_id)
    except PipelineIncomplete as exc:
        return Failed(message=exc.code, data=dict(status='Incomplete', error_code=exc.code,
            records_processed=exc.processed, records_loaded=0))


@flow(name='business-extract-subflow', persist_result=False, log_prints=False, retries=0)
async def extract_subflow(run_id: UUID):
    return await _stage(extract_task, run_id)


@flow(name='business-transform-subflow', persist_result=False, log_prints=False, retries=0)
async def transform_subflow(run_id: UUID):
    return await _stage(transform_task, run_id)


@flow(name='business-load-subflow', persist_result=False, log_prints=False, retries=0)
async def load_subflow(run_id: UUID):
    return await _stage(load_task, run_id)


async def _run_subflow(stage, run_id):
    state = await stage(run_id, return_state=True)
    value = await state.result(raise_on_failure=False)
    if state.is_completed():
        return value
    if (isinstance(value, dict) and value.get('status') == 'Incomplete'
            and value.get('error_code') in {'SOURCE_INCOMPLETE', 'BACKFILL_CONTROL_MISSING', 'SOURCE_OR_WINDOW_CONFLICT'}):
        raise PipelineIncomplete(value['error_code'], value['records_processed'])
    raise RuntimeError('SUBFLOW_UNAVAILABLE') from None


async def _business_performance(run_id):
    factory, _ = await request(run_id)
    marker = await read_publication(factory, run_id)
    if marker is not None:
        return dict(status='Completed', error_code=None, records_processed=0, records_loaded=marker['rows_loaded'])
    processed = 0
    try:
        processed = await _run_subflow(extract_subflow, run_id)
        await _run_subflow(transform_subflow, run_id)
        await _run_subflow(load_subflow, run_id)
        marker = await read_publication(factory, run_id)
        if marker is None:
            raise RuntimeError('PUBLICATION_UNCONFIRMED')
        return dict(status='Completed', error_code=None, records_processed=processed,
            records_loaded=marker['rows_loaded'])
    except PipelineIncomplete as exc:
        return Failed(message=exc.code, data=dict(status='Incomplete', error_code=exc.code,
            records_processed=exc.processed or processed, records_loaded=0))


@flow(name='business-performance-flow', persist_result=False, log_prints=False, retries=0)
async def business_performance_flow(run_id: UUID):
    factory, row = await request(run_id)
    prefect_id = get_run_context().flow_run.id
    await start_execution(factory, run_id, prefect_id, row.environment)
    try:
        outcome = await _business_performance(run_id)
        value = outcome if isinstance(outcome, dict) else outcome.data
        await finish_execution(factory, run_id, prefect_id, value['status'], value['error_code'])
        return outcome
    except asyncio.CancelledError:
        try:
            await finish_execution(factory, run_id, prefect_id, 'Cancelled', 'WORKER_INTERRUPTED')
        except Exception:
            pass  # DB outage leaves Running metadata; lease/marker diagnose recovery.
        raise
    except Exception:
        try:
            await finish_execution(factory, run_id, prefect_id, 'Failed', 'ORCHESTRATION_UNAVAILABLE')
        except Exception:
            pass
        raise RuntimeError('ORCHESTRATION_UNAVAILABLE') from None


async def execute(run_id):
    # Gate before the Prefect engine starts: never use a configured Cloud endpoint.
    require_local_runtime()
    state = await business_performance_flow(run_id, return_state=True)
    value = await state.result(raise_on_failure=False)
    if isinstance(value, dict):
        return value
    raise RuntimeError('ORCHESTRATION_UNAVAILABLE') from None
