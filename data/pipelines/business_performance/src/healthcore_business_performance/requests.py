"""Pipeline entry points for durable submission, publication reads and run status."""
from datetime import date
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import func, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError

from healthcore_business_performance import clock
from healthcore_business_performance.metrics import CALCULATION_VERSION
from app.reporting.models import MonthlyPublicationState as State, PipelinePublication, PipelineRun, PipelineWindowLock, ReportingRequest
from healthcore_business_performance.publication import read_month_snapshot, read_publication
from app.telemetry.source_closure import digest


class PipelineRequestError(Exception):
    """Safe application boundary error; HTTP adapters choose the response transport."""

    def __init__(self, status_code, detail):
        super().__init__(detail)
        self.status_code, self.detail = status_code, detail


async def monthly_pack(factory,environment,month_start):
    async with factory() as session,session.begin():
        await session.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
        if month_start is None:
            month_start=await session.scalar(select(State.month_start).where(State.environment==environment,State.generation>0)
                .group_by(State.month_start).having(func.count(func.distinct(State.country))==2)
                .order_by(State.month_start.desc()).limit(1))
            if month_start is None:
                any_month=await session.scalar(select(State.month_start).where(State.environment==environment,State.generation>0).limit(1))
                raise PipelineRequestError(503 if any_month else 404,'Reporting period incomplete' if any_month else 'Reporting month not found')
        states=(await session.scalars(select(State).where(State.environment==environment,State.month_start==month_start,
            State.generation>0))).all()
        if not states:raise PipelineRequestError(404,'Reporting month not found')
        if {row.country for row in states}!={'US','UK'}:raise PipelineRequestError(503,'Reporting period incomplete')
        rows=[]
        for country in ('US','UK'):
            value=await read_month_snapshot(session,factory,country=country,month_start=month_start)
            if value is None:raise PipelineRequestError(503,'Reporting period incomplete')
            rows.extend({key:(Decimal(item[key]) if key=='total_supply_cost' else item[key]) for key in (
                'clinic_id','country','total_supply_cost','supply_consumption_count','critical_stockout_count','expiry_risk_count','currency')}
                for item in value['rows'])
        return {'month_start':month_start,'clinics':sorted(rows,key=lambda row:(row['country'],row['clinic_id']))}


def validate_run(payload):
    now=clock.now();start=payload.month_start
    age=(now.year-start.year)*12+now.month-start.month
    if start.year!=2027 or age<1:raise PipelineRequestError(422,'Unsupported or unclosed reporting month')
    if age>2 and payload.mode!='backfill':raise PipelineRequestError(422,'Explicit backfill required')


async def submit(factory,environment,actor,key,payload):
    key_hash=digest([environment,str(actor.id),key])
    parameter_hash=digest(payload.model_dump(mode='json'))
    def receipt(stored):
        if stored.parameter_hash!=parameter_hash:raise PipelineRequestError(409,'Idempotency key parameters conflict')
        return {'run_id':stored.run_id,'status':'Pending','status_url':f'/reporting/pipeline-runs/{stored.run_id}'}
    try:
        async with factory() as session,session.begin():
            old=await session.scalar(select(ReportingRequest).where(ReportingRequest.key_hash==key_hash))
            if old is not None:return receipt(old)
            validate_run(payload)  # Existing receipts remain replayable after their window closes.
            active=await session.scalar(select(ReportingRequest).where(ReportingRequest.environment==environment,
                ReportingRequest.country==payload.country,ReportingRequest.month_start==payload.month_start,
                ReportingRequest.status.in_(('Pending','Running'))).with_for_update())
            if active is not None:
                if active.key_hash==key_hash:return receipt(active)
                publication=await read_publication(factory,active.run_id)
                if publication is None:raise PipelineRequestError(409,'Reporting window busy')
                active.status='Completed';active.error_code=None;active.worker_token=None;active.lease_until=None
                active.records_loaded=publication['rows_loaded'];active.finished_at=func.clock_timestamp()
                await session.flush()
            busy=await session.scalar(select(PipelineWindowLock.owner_run_id).where(
                PipelineWindowLock.environment==environment,PipelineWindowLock.country==payload.country,
                PipelineWindowLock.month_start==payload.month_start,PipelineWindowLock.owner_run_id.is_not(None),
                PipelineWindowLock.expires_at>func.clock_timestamp()).limit(1))
            if busy is not None:raise PipelineRequestError(409,'Reporting window busy')
            await session.execute(insert(ReportingRequest).values(run_id=uuid4(),key_hash=key_hash,parameter_hash=parameter_hash,
                environment=environment,country=payload.country,month_start=payload.month_start,month_end=payload.month_end,
                mode=payload.mode,status='Pending',created_at=func.clock_timestamp(),next_attempt_at=func.clock_timestamp(),
                attempts=0,records_processed=0,records_loaded=0).on_conflict_do_nothing(index_elements=[ReportingRequest.key_hash]))
            stored=await session.scalar(select(ReportingRequest).where(ReportingRequest.key_hash==key_hash))
            result=receipt(stored)
        return result
    except IntegrityError:raise PipelineRequestError(409,'Reporting window busy') from None


async def run_status(factory,environment,countries,*,run_id=None,country=None):
    if country is not None and country not in countries:raise PipelineRequestError(403,'Reporting scope denied')
    scopes={country} if country else countries
    async with factory() as session:
        query=select(ReportingRequest).where(ReportingRequest.environment==environment,ReportingRequest.country.in_(scopes))
        if run_id is not None:query=query.where(ReportingRequest.run_id==run_id)
        row=await session.scalar(query.order_by(ReportingRequest.created_at.desc()).limit(1))
        if row is not None:
            publication=await read_publication(factory,row.run_id)
            processed=row.records_processed
            # Extraction checkpoints remain authoritative even if a later task
            # fails. The request counter can still be zero after that failure.
            source=await session.get(PipelineRun,row.run_id)
            if (source is not None and source.environment==environment and source.country==row.country
                    and source.window_start==row.month_start and source.window_end==row.month_end):
                processed=source.records_processed
            return dict(run_id=row.run_id,status='Completed' if publication else row.status,
                started_at=row.started_at,finished_at=publication['computed_at'] if publication else row.finished_at,
                window_start=row.month_start,window_end=row.month_end,records_processed=processed,
                records_loaded=publication['rows_loaded'] if publication else row.records_loaded,
                calculation_version=CALCULATION_VERSION if row.started_at or publication else None,
                error_code=None if publication else (
                    'STORAGE_UNAVAILABLE' if row.error_code=='WORKER_INTERRUPTED' else row.error_code))
        # A specific request UUID is not an oracle for unrelated internal runs.
        published=select(PipelinePublication).where(PipelinePublication.environment==environment,
            PipelinePublication.country.in_(scopes))
        if run_id is not None:published=published.where(PipelinePublication.run_id==run_id)
        publication=await session.scalar(published.order_by(PipelinePublication.computed_at.desc()).limit(1))
        if publication is None:raise PipelineRequestError(404,'Reporting run not found')
        source=await session.get(PipelineRun,publication.run_id)
        return dict(run_id=publication.run_id,status='Completed',started_at=source.started_at,
            finished_at=publication.computed_at,window_start=source.window_start,window_end=source.window_end,
            records_processed=source.records_processed,records_loaded=publication.rows_loaded,
            calculation_version=CALCULATION_VERSION,error_code=None)
