"""Durable scoped request dispatch, with Prefect for CLI and manual HTTP runs."""
import asyncio
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy import case, func, or_, select, update
from sqlalchemy.dialects.postgresql import insert

from app.core.config import get_settings
from app.db import session as database
from healthcore_business_performance import clock
from healthcore_business_performance.errors import is_transient_failure
from healthcore_business_performance.extraction import extract_business_events
from healthcore_business_performance.liveness import WorkerLeaseLost, run_reserved
from healthcore_business_performance.metrics import MetricsInvalid
from app.reporting.models import PipelineExecution, ReportingControl, ReportingRequest
from healthcore_business_performance.publication import PublicationConflict, publish_business_metrics, read_publication
from healthcore_business_performance.transformation import transform_business_metrics
from app.telemetry.source_closure import SyntheticClosureControl, digest


async def register_control(factory,control):
    """Trusted operator/test only. There is intentionally no HTTP write route."""
    control=SyntheticClosureControl.model_validate(control)
    payload=control.model_dump(mode='json')
    async with factory() as session,session.begin():
        await session.execute(insert(ReportingControl).values(control_hash=digest(payload),environment=control.environment,
            country=control.country,month_start=control.month_start.astimezone(UTC).date(),created_at=func.clock_timestamp(),payload=payload)
            .on_conflict_do_nothing(index_elements=[ReportingControl.control_hash]))


async def get_control(factory,environment,country,month_start):
    async with factory() as session:
        row=await session.scalar(select(ReportingControl).where(ReportingControl.environment==environment,
            ReportingControl.country==country,ReportingControl.month_start==month_start)
            .order_by(ReportingControl.created_at.desc(),ReportingControl.control_hash).limit(1))
        if row is None:return None
        control=SyntheticClosureControl.model_validate(row.payload)
        if (digest(row.payload)!=row.control_hash or control.environment!=environment or control.country!=country
            or control.month_start.astimezone(UTC).date()!=month_start):raise ValueError('Invalid source control')
        return control


async def process_once(factory,environment,*,run_id=None,country=None,executor=None,manual_only=False):
    if environment not in ('development','test'):return False
    token=uuid4()
    async with factory() as session,session.begin():
        await session.execute(update(ReportingRequest).where(ReportingRequest.environment==environment,
            ReportingRequest.status=='Running',ReportingRequest.attempts>=3,ReportingRequest.lease_until<=func.clock_timestamp())
            .values(status='Failed',error_code='RETRIES_EXHAUSTED',worker_token=None,lease_until=None,finished_at=func.clock_timestamp()))
        query=(select(ReportingRequest).where(ReportingRequest.environment==environment,
            ReportingRequest.attempts<3,or_((ReportingRequest.status=='Pending') &
                (ReportingRequest.next_attempt_at<=func.clock_timestamp()),
                (ReportingRequest.status=='Running') & (ReportingRequest.lease_until<=func.clock_timestamp())))
            .order_by(ReportingRequest.created_at).with_for_update(skip_locked=True).limit(1))
        if run_id is not None:query=query.where(ReportingRequest.run_id==run_id)
        if country is not None:query=query.where(ReportingRequest.country==country)
        if executor is None or manual_only:query=query.where(ReportingRequest.mode!='scheduled')
        row=await session.scalar(query)
        if row is None:return False
        row.status='Running';row.worker_token=token;row.attempts+=1
        row.started_at=row.started_at or await session.scalar(select(func.clock_timestamp()))
        row.heartbeat_at=await session.scalar(select(func.clock_timestamp()))
        row.lease_until=await session.scalar(select(func.clock_timestamp()+timedelta(seconds=600 if executor else 120)))
        run_id,country,start,mode,attempt=row.run_id,row.country,row.month_start,row.mode,row.attempts
    async def perform():
        status,error,processed,loaded='Failed','RUN_FAILED',0,0
        try:
            publication=await read_publication(factory,run_id)
            if publication is None and executor is not None:
                outcome=await executor(run_id)
                status,error,processed=outcome['status'],outcome['error_code'],outcome['records_processed']
                # Orchestrator state is not evidence of publication.
                publication=await read_publication(factory,run_id)
                if publication is None and status=='Completed':raise RuntimeError('Publication not confirmed')
            elif publication is None:
                control=await get_control(factory,environment,country,start)
                if mode=='backfill' and (control is None or control.manual_backfill_digest is None):
                    status,error='Incomplete','BACKFILL_CONTROL_MISSING'
                else:
                    extracted=await extract_business_events(factory,run_id=run_id,environment=environment,country=country,
                        month_start=datetime(start.year,start.month,1,tzinfo=UTC),control=control,evaluated_at=clock.now())
                    processed=extracted['records_processed']
                    if extracted['status']=='Incomplete':status,error='Incomplete','SOURCE_INCOMPLETE'
                    else:
                        await transform_business_metrics(factory,run_id)
                        publication=await publish_business_metrics(factory,run_id,evaluated_at=clock.now())
            if publication is not None:status,error,loaded='Completed',None,publication['rows_loaded']
        except (MetricsInvalid,PublicationConflict):status,error='Incomplete','SOURCE_OR_WINDOW_CONFLICT'
        except Exception as failure:
            publication=await read_publication(factory,run_id)
            if publication is not None:status,error,loaded='Completed',None,publication['rows_loaded']
            elif attempt<3 and is_transient_failure(failure):status,error='Pending','STORAGE_UNAVAILABLE'
            else:status,error='Failed','RUN_FAILED'
        return status,error,processed,loaded

    try:
        status,error,processed,loaded=await run_reserved(factory,run_id,token,environment,
            600 if executor else 120,perform)
    except asyncio.CancelledError:
        await recover_interrupted(factory,run_id,token,environment)
        raise
    except WorkerLeaseLost:
        await recover_interrupted(factory,run_id,token,environment)
        return True
    async with factory() as session,session.begin():
        await session.execute(update(ReportingRequest).where(ReportingRequest.run_id==run_id,
            ReportingRequest.environment==environment,ReportingRequest.status=='Running',
            ReportingRequest.worker_token==token,ReportingRequest.lease_until>func.clock_timestamp())
            .values(status=status,error_code=error,records_processed=processed,records_loaded=loaded,
                finished_at=None if status=='Pending' else func.clock_timestamp(),worker_token=None,lease_until=None,
                next_attempt_at=func.clock_timestamp()+timedelta(seconds=5 if attempt==1 else 20)))
    return True


async def recover_interrupted(factory,run_id,token,environment):
    """Best-effort release of this live reservation, resolving a possible commit."""
    try:
        marker=await read_publication(factory,run_id)
        async with factory() as session,session.begin():
            interrupted=await session.execute(update(ReportingRequest).where(ReportingRequest.run_id==run_id,
                ReportingRequest.environment==environment,ReportingRequest.status=='Running',
                ReportingRequest.worker_token==token,ReportingRequest.lease_until>func.clock_timestamp())
                .values(status='Completed' if marker else case(
                        (ReportingRequest.attempts>=3,'Failed'),else_='Pending'),
                    error_code=None if marker else case(
                        (ReportingRequest.attempts>=3,'RETRIES_EXHAUSTED'),else_='WORKER_INTERRUPTED'),
                    records_loaded=marker['rows_loaded'] if marker else 0,
                    finished_at=func.clock_timestamp() if marker else case(
                        (ReportingRequest.attempts>=3,func.clock_timestamp()),else_=None),
                    worker_token=None,lease_until=None,next_attempt_at=func.clock_timestamp())
                .returning(ReportingRequest.attempts))
            attempt=interrupted.scalar_one_or_none()
            if attempt is not None:
                await session.execute(update(PipelineExecution).where(PipelineExecution.run_id==run_id,
                    PipelineExecution.attempt==attempt,PipelineExecution.status=='Running')
                    .values(status='Cancelled',error_code='WORKER_INTERRUPTED',finished_at=func.clock_timestamp()))
    except Exception:
        # An unavailable DB leaves the lease to expire; never fabricate completion.
        pass


def start():
    settings=get_settings()
    if settings.app_environment not in ('development','test') or database.SessionLocal is None:return None
    from prefect.settings import get_current_settings
    from prefect.server.api.server import SubprocessASGIServer
    # A configured server or an already-running engine belongs to its caller.
    # Only the default ephemeral engine created by this API worker is ours.
    owns_server = not get_current_settings().api.url and not SubprocessASGIServer().running
    async def run():
        from healthcore_business_performance.threaded_execution import execute_threaded
        factory = database.SessionLocal
        async def execute(run_id):
            return await execute_threaded(run_id, factory)
        while True:
            # Manual HTTP requests use the same Prefect path as CLI/scheduled
            # runs; the durable dispatcher remains outside the HTTP handler.
            try:await process_once(database.SessionLocal,settings.app_environment,executor=execute,manual_only=True)
            except asyncio.CancelledError:raise
            except Exception:pass  # No payload, actor, SQL or credential logging.
            await asyncio.sleep(1)
    task = asyncio.create_task(run())
    task.owns_prefect_server = owns_server
    return task


async def stop(task):
    if task is not None:
        task.cancel();await asyncio.gather(task,return_exceptions=True)
        if getattr(task, 'owns_prefect_server', False):
            from prefect.server.api.server import SubprocessASGIServer
            await asyncio.to_thread(SubprocessASGIServer().stop)
