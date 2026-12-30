"""Durable Prefect correlation and scoped, checkpoint-based operator diagnostics."""
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert

from healthcore_business_performance.extraction import load_snapshot
from app.reporting.models import PipelineExecution, PipelineExecutionDiagnostic, ReportingRequest
from healthcore_business_performance.execution_context import execution_id, execution_origin
from healthcore_business_performance.publication import read_publication
from healthcore_business_performance.transformation import load_output

ERROR_CODES = frozenset(('SOURCE_INCOMPLETE', 'BACKFILL_CONTROL_MISSING',
    'SOURCE_OR_WINDOW_CONFLICT', 'ORCHESTRATION_UNAVAILABLE', 'WORKER_INTERRUPTED'))
TERMINAL = frozenset(('Completed', 'Incomplete', 'Failed', 'Cancelled'))


class ObservationInvalid(ValueError):
    def __init__(self):
        super().__init__('OBSERVATION_INVALID')


class ObservationUnavailable(RuntimeError):
    def __init__(self):
        super().__init__('OBSERVATION_UNAVAILABLE')


async def record_diagnostic(factory, run_id, task_name, status, *, error_code=None, cache_hit=None):
    """Independent transaction: publication rollback never removes this evidence."""
    prefect_id = execution_id.get()
    if prefect_id is None:
        return  # Pure/adaptor callers without a Prefect execution have no such row.
    try:
        async with factory() as session, session.begin():
            parent = await session.get(PipelineExecution, prefect_id)
            request = await session.get(ReportingRequest, run_id)
            if parent is None or parent.run_id != run_id or request is None:
                raise ObservationInvalid()
            origin = 'scheduled' if request.mode == 'scheduled' else execution_origin.get()
            values = dict(prefect_flow_run_id=prefect_id, task_name=task_name, status=status,
                error_code=error_code, cache_hit=cache_hit, origin=origin, observed_at=func.clock_timestamp())
            statement = insert(PipelineExecutionDiagnostic).values(values)
            await session.execute(statement.on_conflict_do_update(
                index_elements=[PipelineExecutionDiagnostic.prefect_flow_run_id, PipelineExecutionDiagnostic.task_name],
                set_={key: getattr(statement.excluded, key) for key in ('status','error_code','cache_hit','origin','observed_at')}))
    except ObservationInvalid:
        raise
    except Exception:
        raise ObservationUnavailable() from None


async def read_diagnostics(factory, run_id, *, environment, country):
    """Trusted local read, separately scoped; no public DTO or endpoint changes."""
    if not isinstance(run_id, UUID) or environment not in ('development', 'test') or country not in ('US', 'UK'):
        raise ObservationInvalid()
    try:
        async with factory() as session:
            request = await session.scalar(select(ReportingRequest).where(ReportingRequest.run_id == run_id,
                ReportingRequest.environment == environment, ReportingRequest.country == country))
            if request is None:
                return []
            rows = (await session.scalars(select(PipelineExecutionDiagnostic).join(PipelineExecution)
                .where(PipelineExecution.run_id == run_id)
                .order_by(PipelineExecutionDiagnostic.observed_at, PipelineExecutionDiagnostic.task_name))).all()
            return [dict(prefect_flow_run_id=str(row.prefect_flow_run_id), task_name=row.task_name,
                         status=row.status, error_code=row.error_code, cache_hit=row.cache_hit,
                         origin=row.origin, observed_at=row.observed_at.isoformat()) for row in rows]
    except Exception:
        raise ObservationUnavailable() from None


def identities(run_id, prefect_flow_run_id):
    if not isinstance(run_id, UUID) or not isinstance(prefect_flow_run_id, UUID):
        raise ObservationInvalid()


async def start_execution(factory, run_id, prefect_flow_run_id, environment):
    identities(run_id, prefect_flow_run_id)
    if environment not in ('development', 'test'):
        raise ObservationInvalid()
    try:
        async with factory() as session, session.begin():
            request = await session.scalar(select(ReportingRequest).where(
                ReportingRequest.run_id == run_id, ReportingRequest.environment == environment))
            if request is None:
                raise ObservationInvalid()
            await session.execute(insert(PipelineExecution).values(prefect_flow_run_id=prefect_flow_run_id,
                run_id=run_id, attempt=request.attempts, started_at=func.clock_timestamp(), status='Running')
                .on_conflict_do_nothing(index_elements=[PipelineExecution.prefect_flow_run_id]))
            stored = await session.get(PipelineExecution, prefect_flow_run_id)
            if stored.run_id != run_id:
                raise ObservationInvalid()
    except ObservationInvalid:
        raise
    except Exception:
        raise ObservationUnavailable() from None


async def finish_execution(factory, run_id, prefect_flow_run_id, status, error_code=None):
    identities(run_id, prefect_flow_run_id)
    if (status not in TERMINAL or (error_code is not None and error_code not in ERROR_CODES)
            or status == 'Completed' and error_code is not None):
        raise ObservationInvalid()
    try:
        if status == 'Completed' and await read_publication(factory, run_id) is None:
            raise ObservationInvalid()
        async with factory() as session, session.begin():
            stored = await session.get(PipelineExecution, prefect_flow_run_id)
            if stored is None or stored.run_id != run_id:
                raise ObservationInvalid()
            # A repeated ACK/recovery cannot overwrite a terminal observation.
            await session.execute(update(PipelineExecution).where(
                PipelineExecution.prefect_flow_run_id == prefect_flow_run_id,
                PipelineExecution.run_id == run_id, PipelineExecution.status == 'Running')
                .values(status=status, error_code=error_code, finished_at=func.clock_timestamp()))
    except ObservationInvalid:
        raise
    except Exception:
        raise ObservationUnavailable() from None


async def inspect_run(factory, run_id, *, environment, country):
    """Trusted local operator only; this adds no HTTP route or permission grant."""
    if not isinstance(run_id, UUID) or environment not in ('development', 'test') or country not in ('US', 'UK'):
        raise ObservationInvalid()
    try:
        async with factory() as session:
            request = await session.scalar(select(ReportingRequest).where(ReportingRequest.run_id == run_id,
                ReportingRequest.environment == environment, ReportingRequest.country == country))
            if request is None:
                return None
            now = await session.scalar(select(func.clock_timestamp()))
            executions = (await session.scalars(select(PipelineExecution).where(PipelineExecution.run_id == run_id)
                .order_by(PipelineExecution.started_at, PipelineExecution.prefect_flow_run_id))).all()
        snapshot = await load_snapshot(factory, run_id)
        source = snapshot['reference'] if snapshot else None
        output = await load_output(factory, run_id) if source and source['status'] == 'Extracted' else None
        marker = await read_publication(factory, run_id)
        if source and (source['environment'] != environment or source['country'] != country):
            raise ObservationInvalid()
        if marker and (marker['environment'] != environment or marker['country'] != country):
            raise ObservationInvalid()
        phase = 'Requested'
        if source:
            phase = source['status']
        if output:
            phase = 'Transformed'
        if marker:
            phase = 'Completed'
        return dict(run_id=str(run_id), environment=environment, country=country,
            month_start=request.month_start.isoformat(), request_status=request.status,
            phase=phase, publication_confirmed=marker is not None,
            records_processed=source['records_processed'] if source else 0,
            records_staged=output['reference']['rows_staged'] if output else 0,
            records_loaded=marker['rows_loaded'] if marker else 0,
            input_hash=source['input_hash'] if source else None,
            snapshot_hash=source['snapshot_hash'] if source else None,
            extraction_version=source['extraction_version'] if source else None,
            calculation_version=marker['calculation_version'] if marker else (
                output['reference']['calculation_version'] if output else None),
            output_hash=marker['output_hash'] if marker else (output['reference']['output_hash'] if output else None),
            generation=marker['generation'] if marker else None,
            worker_live=request.status == 'Running' and request.lease_until is not None and request.lease_until > now,
            lease_until=request.lease_until.isoformat() if request.lease_until else None,
            heartbeat_at=request.heartbeat_at.isoformat() if request.heartbeat_at else None,
            attempts=request.attempts,
            executions=[dict(prefect_flow_run_id=str(row.prefect_flow_run_id), attempt=row.attempt,
                status='Unconfirmed' if row.status == 'Completed' and marker is None else row.status,
                error_code='PUBLICATION_UNCONFIRMED' if row.status == 'Completed' and marker is None else row.error_code,
                started_at=row.started_at.isoformat(), finished_at=row.finished_at.isoformat() if row.finished_at else None)
                for row in executions])
    except Exception:
        raise ObservationUnavailable() from None
