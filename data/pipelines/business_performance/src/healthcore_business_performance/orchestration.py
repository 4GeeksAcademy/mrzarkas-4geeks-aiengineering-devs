"""Prefect tasks pass UUID references only; PostgreSQL owns business completion."""
import asyncio
import json
from datetime import UTC, datetime, timedelta
from urllib.parse import urlsplit
from uuid import UUID

from prefect import flow, task, get_run_logger
from prefect.cache_policies import NO_CACHE
from prefect.context import get_run_context
from prefect.settings import get_current_settings
from prefect.states import Failed, State
from sqlalchemy.engine import make_url

from app.core.config import get_settings
from app.db import session as database
from healthcore_business_performance import clock, jobs
from healthcore_business_performance.errors import is_transient_failure
from healthcore_business_performance.extraction import extract_business_events, load_snapshot
from healthcore_business_performance.metrics import MetricsInvalid
from healthcore_business_performance.kpi_tasks import calculate_clinic_supply_tasks as calculate_metrics
from healthcore_business_performance.computation_cache import input_identity, cache_key_fn, storage_directory, validate_pack, needs_refresh
from healthcore_business_performance.execution_context import execution_id, session_factory
from app.reporting.models import ReportingRequest
from healthcore_business_performance.observability import finish_execution, start_execution, record_diagnostic
from healthcore_business_performance.publication import PublicationConflict, publish_business_metrics, read_publication
from healthcore_business_performance.transformation import transform_business_metrics


class PipelineIncomplete(Exception):
    def __init__(self, code, processed=0):
        super().__init__(code)
        self.code, self.processed = code, processed


class CalculationRetryLimit(ConnectionError):
    """A child has spent its retry budget; only the durable dispatcher may resume."""


def require_local_runtime():
    settings = get_current_settings()
    url = urlsplit(settings.api.url or '')
    if settings.api.key or (settings.api.url and (url.scheme != 'http' or url.hostname not in ('127.0.0.1', 'localhost', '::1'))):
        raise RuntimeError('LOCAL_PREFECT_REQUIRED')
    if settings.server.analytics_enabled or settings.logging.to_api.enabled:
        raise RuntimeError('PRIVATE_PREFECT_SETTINGS_REQUIRED')
    application = get_settings()
    factory = session_factory.get() or database.SessionLocal
    if (application.app_environment not in ('development', 'test') or factory is None
            or not application.database_url
            or make_url(application.require_database_url()).host not in ('127.0.0.1', 'localhost', '::1')):
        raise RuntimeError('SYNTHETIC_RUNTIME_REQUIRED')
    return factory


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
    except Exception as error:
        current, seen = error, set()
        while current is not None and id(current) not in seen:
            seen.add(id(current))
            if isinstance(current, CalculationRetryLimit):
                return False  # Avoid multiplying child x parent x dispatcher retries.
            current = current.__cause__ or current.__context__
        return is_transient_failure(error)
    return False


TASK_OPTIONS = dict(persist_result=False, cache_policy=NO_CACHE, log_prints=False,
    retries=2, retry_delay_seconds=[1, 5], retry_condition_fn=retry_transient)


@task(name='calculate-business-metrics', persist_result=True, cache_key_fn=cache_key_fn,
      cache_expiration=timedelta(hours=1), cache_result_in_memory=False, result_serializer='json',
      log_prints=False, retries=2, retry_delay_seconds=[1, 5], retry_condition_fn=retry_transient, timeout_seconds=30)
async def calculate_metrics_task(run_id: UUID, identity: dict):
    # Only safe UUID/hash/scope references are Prefect parameters. Read the
    # immutable checkpoint inside the worker; never serialize events or DSNs.
    factory, _ = await request(run_id)
    snapshot = await load_snapshot(factory, run_id)
    if snapshot is None or input_identity(snapshot) != identity:
        raise MetricsInvalid('CACHE_INPUT_INVALID')
    return await asyncio.to_thread(calculate_metrics, snapshot)


def cached_calculation(identity, *, refresh=False):
    path = storage_directory(identity)
    configured = calculate_metrics_task.with_options(result_storage=path/'results', refresh_cache=refresh)
    # Prefect 3.9.5 persists its transaction key metadata here independently of
    # the ephemeral orchestration server. Both this index and result files must
    # survive to permit a hit in a later process. No essential IO is cached.
    configured.cache_policy = configured.cache_policy.configure(key_storage=path/'keys')
    return configured


async def diagnostic(factory, run_id, task_name, status, **details):
    for attempt in range(3):
        try:
            await record_diagnostic(factory, run_id, task_name, status, **details)
            return
        except Exception as error:
            if attempt == 2 or not is_transient_failure(error):
                get_run_logger().warning('EXECUTION_DIAGNOSTIC_PENDING')
                return  # DB outage cannot erase an already valid publication.
            await asyncio.sleep((1, 5)[attempt])


@task(name='evaluate-business-publication', persist_result=False, cache_policy=NO_CACHE,
      log_prints=False, retries=1, retry_delay_seconds=[1], retry_condition_fn=retry_transient, timeout_seconds=10)
async def evaluation_snapshot_task(run_id: UUID):
    """Optional aggregate validation summary; no duplicate board pack or source dump."""
    factory, row = await request(run_id)
    marker = await read_publication(factory, run_id)
    if marker is None or marker['country'] != row.country or marker['environment'] != row.environment:
        raise ValueError('EVALUATION_UNCONFIRMED')
    return dict(run_id=str(run_id), country=row.country, month_start=row.month_start.isoformat(),
                records_loaded=marker['rows_loaded'], output_hash=marker['output_hash'])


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
    computed = False
    async def compute(snapshot):
        nonlocal computed
        computed = True
        identity = input_identity(snapshot)
        refreshed = needs_refresh(snapshot, identity)
        try:
            state = await cached_calculation(identity, refresh=refreshed)(run_id, identity, return_state=True)
            value = await state.result(raise_on_failure=False)
        except (FileNotFoundError, json.JSONDecodeError):
            refreshed = True
            state = await cached_calculation(identity, refresh=True)(run_id, identity, return_state=True)
            value = await state.result(raise_on_failure=False)
        if not state.is_completed() and isinstance(value, (FileNotFoundError, json.JSONDecodeError)):
            refreshed = True
            state = await cached_calculation(identity, refresh=True)(run_id, identity, return_state=True)
            value = await state.result(raise_on_failure=False)
        if not state.is_completed():
            if isinstance(value, BaseException):
                if is_transient_failure(value):
                    raise CalculationRetryLimit('CALCULATION_RETRIES_EXHAUSTED') from None
                raise value
            raise RuntimeError('CALCULATION_UNAVAILABLE')
        hit = state.name == 'Cached'
        try:
            validate_pack(snapshot, value)
        except MetricsInvalid:
            if not hit:
                raise
            # A corrupt persisted aggregate is not a valid hit. Refresh the
            # same content identity and validate before creating any checkpoint.
            state = await cached_calculation(identity, refresh=True)(run_id, identity, return_state=True)
            value = await state.result()
            validate_pack(snapshot, value)
            hit, refreshed = False, True
        await diagnostic(factory, run_id, 'calculate-business-metrics', 'Completed', cache_hit=hit,
                         error_code='CACHE_RECOMPUTED' if refreshed else None)
        return value
    try:
        await transform_business_metrics(factory, run_id, compute=compute)
        if not computed:
            await diagnostic(factory, run_id, 'calculate-business-metrics', 'Completed', cache_hit=None)
        return str(run_id)
    except MetricsInvalid:
        await diagnostic(factory, run_id, 'calculate-business-metrics', 'Failed', error_code='TRANSFORMATION_FAILED')
        raise PipelineIncomplete('SOURCE_OR_WINDOW_CONFLICT') from None
    except Exception:
        await diagnostic(factory, run_id, 'calculate-business-metrics', 'Failed', error_code='TRANSFORMATION_FAILED')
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
async def extract_subflow(run_id: UUID) -> int | State:
    return await _stage(extract_task, run_id)


@flow(name='business-transform-subflow', persist_result=False, log_prints=False, retries=0)
async def transform_subflow(run_id: UUID, *, expected_records_processed: int | None = None) -> str | State:
    if expected_records_processed is not None:
        factory, _ = await request(run_id)
        snapshot = await load_snapshot(factory, run_id)
        if (type(expected_records_processed) is not int or expected_records_processed < 0 or snapshot is None
                or snapshot['reference']['records_processed'] != expected_records_processed):
            return Failed(message='SOURCE_OR_WINDOW_CONFLICT', data=dict(status='Incomplete',
                error_code='SOURCE_OR_WINDOW_CONFLICT', records_processed=0, records_loaded=0))
    return await _stage(transform_task, run_id)


@flow(name='business-load-subflow', persist_result=False, log_prints=False, retries=0)
async def load_subflow(run_id: UUID) -> int | State:
    return await _stage(load_task, run_id)


async def _run_subflow(stage, run_id, **parameters):
    state = await stage(run_id, **parameters, return_state=True)
    value = await state.result(raise_on_failure=False)
    if state.is_completed():
        return value
    if (isinstance(value, dict) and value.get('status') == 'Incomplete'
            and value.get('error_code') in {'SOURCE_INCOMPLETE', 'BACKFILL_CONTROL_MISSING', 'SOURCE_OR_WINDOW_CONFLICT'}):
        raise PipelineIncomplete(value['error_code'], value['records_processed'])
    if isinstance(value, BaseException) and is_transient_failure(value):
        raise ConnectionError('SUBFLOW_UNAVAILABLE') from None
    raise RuntimeError('SUBFLOW_UNAVAILABLE') from None


async def _business_performance(run_id):
    factory, _ = await request(run_id)
    marker = await read_publication(factory, run_id)
    if marker is not None:
        source = await load_snapshot(factory, run_id)
        return dict(status='Completed', error_code=None,
                    records_processed=source['reference']['records_processed'] if source else 0,
                    records_loaded=marker['rows_loaded'])
    processed = 0
    try:
        processed = await _run_subflow(extract_subflow, run_id)
        transformed = await _run_subflow(transform_subflow, run_id, expected_records_processed=processed)
        try:
            output_run_id = UUID(transformed)
        except (ValueError, TypeError, AttributeError):
            raise PipelineIncomplete('SOURCE_OR_WINDOW_CONFLICT', processed) from None
        if output_run_id != run_id:
            raise PipelineIncomplete('SOURCE_OR_WINDOW_CONFLICT', processed)
        await _run_subflow(load_subflow, output_run_id)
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
    token = execution_id.set(prefect_id)
    try:
        outcome = await _business_performance(run_id)
        value = outcome if isinstance(outcome, dict) else outcome.data
        if value['status'] == 'Completed':
            # Inspect the optional task state without returning a failed child
            # state as the principal flow's result. Business output stays valid.
            try:
                state = await evaluation_snapshot_task(run_id, return_state=True)
                await state.result(raise_on_failure=False)
                success = state.is_completed()
            except Exception:
                success = False
            if not success:
                get_run_logger().warning('OPTIONAL_EVALUATION_FAILED')
            await diagnostic(factory, run_id, 'evaluate-business-publication', 'Completed' if success else 'Failed',
                             error_code=None if success else 'EVALUATION_FAILED')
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
    finally:
        execution_id.reset(token)


async def execute(run_id):
    # Gate before the Prefect engine starts: never use a configured Cloud endpoint.
    require_local_runtime()
    state = await business_performance_flow(run_id, return_state=True)
    value = await state.result(raise_on_failure=False)
    if isinstance(value, dict):
        return value
    if isinstance(value, BaseException) and is_transient_failure(value):
        raise ConnectionError('ORCHESTRATION_UNAVAILABLE') from None
    raise RuntimeError('ORCHESTRATION_UNAVAILABLE') from None
