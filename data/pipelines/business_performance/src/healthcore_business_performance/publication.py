"""Internal synthetic monthly publication, with durable leases and fencing."""
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import insert

from healthcore_business_performance.extraction import load_snapshot
from healthcore_business_performance.metrics import CALCULATION_VERSION, decimal_text, output_digest
from app.reporting.models import (MonthlyClinicSupplyPerformance as Monthly, MonthlyClinicSupplyLineage as Lineage, MonthlyPublicationState as State,
    PipelinePublication as Publication, PipelineRun, PipelineWindowLock as Window)
from healthcore_business_performance.transformation import load_output
from app.telemetry.source_closure import SyntheticClosureControl, _snapshot, month_bounds


class PublicationUnavailable(RuntimeError):
    pass


class PublicationConflict(ValueError):
    pass


class WindowBusy(PublicationConflict):
    pass


class StaleLease(PublicationConflict):
    pass


@dataclass(frozen=True)
class Lease:
    source_instance: UUID
    country: str
    month_start: date
    environment: str
    owner_run_id: UUID
    fencing_token: int
    expires_at: datetime


def scope(lease):
    return (Window.source_instance == lease.source_instance, Window.country == lease.country,
            Window.month_start == lease.month_start, Window.environment == lease.environment)


async def context(factory, run_id):
    try:
        output, snapshot = await load_output(factory, run_id), await load_snapshot(factory, run_id)
        if output is None or snapshot is None:
            raise PublicationConflict('OUTPUT_NOT_READY')
        async with factory() as session:
            run = await session.get(PipelineRun, run_id)
            if run is None or run.source_instance is None:
                raise PublicationConflict('SOURCE_SCOPE_INVALID')
            return dict(run_id=run_id, source_instance=run.source_instance, country=run.country,
                environment=run.environment, month_start=run.window_start, snapshot_at=run.started_at,
                output=output, snapshot=snapshot)
    except PublicationConflict:
        raise
    except Exception:
        raise PublicationUnavailable('Publication unavailable') from None


def ttl(seconds):
    if type(seconds) is not int or not 1 <= seconds <= 3600:
        raise ValueError('Invalid lease duration')
    return timedelta(seconds=seconds)


async def acquire_window(factory, run_id, *, lease_seconds=120):
    duration, value = ttl(lease_seconds), await context(factory, run_id)
    try:
        async with factory() as session, session.begin():
            statement = insert(Window).values(source_instance=value['source_instance'], country=value['country'],
                month_start=value['month_start'], environment=value['environment'], owner_run_id=run_id,
                fencing_token=1, expires_at=func.clock_timestamp()+duration)
            row = (await session.execute(statement.on_conflict_do_update(
                index_elements=[Window.source_instance, Window.country, Window.month_start],
                set_={'owner_run_id':run_id, 'fencing_token':Window.fencing_token+1,
                      'expires_at':func.clock_timestamp()+duration},
                where=(Window.expires_at <= func.clock_timestamp()) & (Window.environment == value['environment']))
                .returning(Window.owner_run_id, Window.fencing_token, Window.expires_at))).first()
            if row is None:
                existing = await session.get(Window, (value['source_instance'], value['country'], value['month_start']))
                now = await session.scalar(select(func.clock_timestamp()))
                if (existing is None or existing.owner_run_id != run_id or existing.expires_at <= now
                        or existing.environment != value['environment']):
                    raise WindowBusy('WINDOW_BUSY')
                row = (existing.owner_run_id, existing.fencing_token, existing.expires_at)
            lease = Lease(value['source_instance'], value['country'], value['month_start'], value['environment'], *row)
        return lease
    except PublicationConflict:
        raise
    except Exception:
        raise PublicationUnavailable('Publication unavailable') from None


async def renew_window(factory, lease, *, lease_seconds=120):
    duration = ttl(lease_seconds)
    try:
        async with factory() as session, session.begin():
            expires = await session.scalar(update(Window).where(*scope(lease), Window.owner_run_id == lease.owner_run_id,
                Window.fencing_token == lease.fencing_token, Window.expires_at > func.clock_timestamp())
                .values(expires_at=func.clock_timestamp()+duration).returning(Window.expires_at))
            if expires is None:
                raise StaleLease('STALE_LEASE')
        return Lease(lease.source_instance, lease.country, lease.month_start, lease.environment,
                     lease.owner_run_id, lease.fencing_token, expires)
    except PublicationConflict:
        raise
    except Exception:
        raise PublicationUnavailable('Publication unavailable') from None


async def release_window(factory, lease):
    try:
        async with factory() as session, session.begin():
            released = await session.scalar(update(Window).where(*scope(lease), Window.owner_run_id == lease.owner_run_id,
                Window.fencing_token == lease.fencing_token).values(owner_run_id=None,
                    expires_at=func.clock_timestamp()).returning(Window.fencing_token))
            if released is None:
                raise StaleLease('STALE_LEASE')
    except PublicationConflict:
        raise
    except Exception:
        raise PublicationUnavailable('Publication unavailable') from None


MARKER_FIELDS = {'run_id','parent_run_id','source_instance','country','environment','month_start','generation',
    'rows_loaded','snapshot_at','computed_at','output_hash','calculation_version','status','publication_created'}


def marker(row):
    value = row.result
    if (set(value) != MARKER_FIELDS or value['status'] != 'Completed' or value['publication_created'] is not True
        or value['run_id'] != str(row.run_id) or value['source_instance'] != str(row.source_instance)
        or value['generation'] != row.generation or value['rows_loaded'] != row.rows_loaded
        or value['output_hash'] != row.output_hash or value['country'] != row.country
        or value['environment'] != row.environment or value['month_start'] != row.month_start.isoformat()
        or value['parent_run_id'] != (str(row.parent_run_id) if row.parent_run_id else None)
        or value['snapshot_at'] != row.snapshot_at.isoformat() or value['computed_at'] != row.computed_at.isoformat()
        or value['calculation_version'] != CALCULATION_VERSION):
        raise PublicationUnavailable('Publication unavailable')
    return value


async def read_publication(factory, run_id):
    """Historical durable confirmation, including after an unknown commit ACK."""
    try:
        async with factory() as session:
            row = await session.get(Publication, run_id)
            return marker(row) if row is not None else None
    except Exception:
        raise PublicationUnavailable('Publication unavailable') from None


def metric_rows(rows):
    return [dict(clinic_id=row.clinic_id, country=row.country, month_start=row.month_start.isoformat(),
        total_supply_cost=decimal_text(row.total_supply_cost), supply_consumption_count=row.supply_consumption_count,
        critical_stockout_count=row.critical_stockout_count, expiry_risk_count=row.expiry_risk_count,
        currency=row.currency) for row in rows]


async def publish_business_metrics(factory, run_id, *, lease=None, evaluated_at=None):
    existing = await read_publication(factory, run_id)
    if existing is not None:
        return existing
    value = await context(factory, run_id)
    lease = lease or await acquire_window(factory, run_id)
    if (lease.owner_run_id != run_id or lease.source_instance != value['source_instance']
        or lease.country != value['country'] or lease.month_start != value['month_start']
        or lease.environment != value['environment']):
        raise StaleLease('STALE_LEASE')
    source, output = value['snapshot']['reference'], value['output']
    now = evaluated_at or datetime.now(UTC)
    if now.tzinfo is None:
        raise ValueError('Evaluation requires timezone')
    try:
        control = SyntheticClosureControl.model_validate(source['source_control'])
        start, end = month_bounds(datetime.fromisoformat(source['period']['from']))
        from healthcore_business_performance.read_bounds import bounded_factory
        from healthcore_business_performance.extraction import snapshot_calendar_options
        fresh, _ = await _snapshot(bounded_factory(factory), value['environment'], value['country'], start, end, control, now,
                                  **snapshot_calendar_options(start))
        if fresh['status'] != 'Complete' or fresh['input_hash'] != source['snapshot_hash']:
            raced = await read_publication(factory,run_id)
            if raced is not None:
                return raced
            raise PublicationConflict('SNAPSHOT_CHANGED')
        async with factory() as session, session.begin():
            window = await session.scalar(select(Window).where(*scope(lease)).with_for_update())
            # A same-run caller may have committed while we waited on this row.
            already = await session.get(Publication, run_id)
            if already is not None:
                return marker(already)
            at = await session.scalar(select(func.clock_timestamp()))
            if (window is None or window.owner_run_id != run_id or window.fencing_token != lease.fencing_token
                or window.expires_at <= at):
                raise StaleLease('STALE_LEASE')
            await session.execute(insert(State).values(country=value['country'], month_start=value['month_start'],
                source_instance=value['source_instance'], environment=value['environment'], generation=0, clinic_ids=[])
                .on_conflict_do_nothing(index_elements=[State.country, State.month_start]))
            state = await session.scalar(select(State).where(State.country == value['country'],
                State.month_start == value['month_start']).with_for_update())
            ids = sorted(row['clinic_id'] for row in output['rows'])
            if state.source_instance != value['source_instance'] or state.environment != value['environment']:
                raise PublicationConflict('PUBLICATION_SCOPE_CONFLICT')
            if state.generation and state.clinic_ids != ids:
                raise PublicationConflict('CATALOGUE_CHANGED')
            if state.snapshot_at is not None and (value['snapshot_at'] < state.snapshot_at
                or value['snapshot_at'] == state.snapshot_at and state.output_hash != output['reference']['output_hash']):
                raise PublicationConflict('STALE_SNAPSHOT')
            before = (await session.scalars(select(Monthly).where(Monthly.month_start == value['month_start'],
                Monthly.country == value['country']))).all()
            if (not state.generation and before or state.generation and
                    ({row.clinic_id for row in before} != set(ids) or any(row.run_id != state.current_run_id
                        or row.publication_generation != state.generation for row in before))):
                raise PublicationConflict('DESTINATION_STATE_CONFLICT')
            mixed = await session.scalar(select(Monthly.id).where(Monthly.month_start == value['month_start'],
                Monthly.clinic_id.in_(ids), Monthly.country != value['country']).limit(1))
            if mixed is not None:
                raise PublicationConflict('CLINIC_COUNTRY_CONFLICT')
            generation = state.generation+1
            values = [dict(row, month_start=value['month_start'], total_supply_cost=Decimal(row['total_supply_cost']),
                computed_at=at) for row in output['rows']]
            statement = insert(Monthly).values(values)
            identities = (await session.execute(statement.on_conflict_do_update(index_elements=[Monthly.clinic_id,Monthly.month_start],
                set_={field:getattr(statement.excluded,field) for field in ('country','total_supply_cost','supply_consumption_count',
                    'critical_stockout_count','expiry_risk_count','currency','computed_at')})
                .returning(Monthly.id, Monthly.clinic_id))).all()
            lineage = insert(Lineage).values([dict(monthly_id=monthly_id, run_id=run_id,
                calculation_version=CALCULATION_VERSION, source_manifest_hash=source['snapshot_hash'],
                publication_generation=generation) for monthly_id, clinic_id in identities])
            await session.execute(lineage.on_conflict_do_update(index_elements=[Lineage.monthly_id],
                set_={field:getattr(lineage.excluded,field) for field in ('run_id','calculation_version',
                    'source_manifest_hash','publication_generation')}))
            stored = (await session.scalars(select(Monthly).where(Monthly.month_start == value['month_start'],
                Monthly.country == value['country']).order_by(Monthly.clinic_id)
                .execution_options(populate_existing=True))).all()
            if metric_rows(stored) != output['rows']:
                raise PublicationConflict('DESTINATION_NOT_RECONCILED')
            result = dict(run_id=str(run_id), parent_run_id=str(state.current_run_id) if state.current_run_id else None,
                source_instance=str(value['source_instance']), country=value['country'], environment=value['environment'],
                month_start=value['month_start'].isoformat(), generation=generation, rows_loaded=len(stored),
                snapshot_at=value['snapshot_at'].isoformat(), computed_at=at.isoformat(),
                output_hash=output['reference']['output_hash'], calculation_version=CALCULATION_VERSION,
                status='Completed', publication_created=True)
            session.add(Publication(run_id=run_id, parent_run_id=state.current_run_id,
                source_instance=value['source_instance'], environment=value['environment'], country=value['country'],
                month_start=value['month_start'], generation=generation, rows_loaded=len(stored),
                snapshot_at=value['snapshot_at'], computed_at=at, output_hash=result['output_hash'], result=result))
            state.current_run_id, state.generation = run_id, generation
            state.snapshot_at, state.output_hash, state.clinic_ids = value['snapshot_at'], result['output_hash'], ids
            if window.expires_at <= await session.scalar(select(func.clock_timestamp())):
                raise StaleLease('STALE_LEASE')
            window.owner_run_id, window.expires_at = None, at
    except PublicationConflict:
        raise
    except Exception:
        raise PublicationUnavailable('Publication unavailable') from None
    confirmed = await read_publication(factory, run_id)
    if confirmed is None:
        raise PublicationUnavailable('Publication unavailable')
    return confirmed


async def read_month(factory, *, country, month_start):
    """One consistent regional generation, no public route or combined money total."""
    if country not in ('US','UK') or not isinstance(month_start,date) or month_start.day != 1:
        raise ValueError('Invalid publication period')
    try:
        async with factory() as session, session.begin():
            from sqlalchemy import text
            await session.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
            return await read_month_snapshot(session,factory,country=country,month_start=month_start)
    except Exception:
        raise PublicationUnavailable('Publication unavailable') from None


async def read_month_snapshot(session,factory,*,country,month_start):
    """Caller owns a READ ONLY REPEATABLE READ snapshot, including combined reads."""
    state = await session.get(State,(country,month_start))
    if state is None or not state.generation:
        return None
    publication = await session.get(Publication,state.current_run_id)
    if (publication is None or publication.generation != state.generation or publication.output_hash != state.output_hash
        or publication.source_instance != state.source_instance or publication.environment != state.environment
        or publication.snapshot_at != state.snapshot_at or publication.country != country
        or publication.month_start != month_start):
        raise PublicationUnavailable('Publication unavailable')
    result = marker(publication)
    rows = (await session.scalars(select(Monthly).where(Monthly.country == country,
        Monthly.month_start == month_start).order_by(Monthly.clinic_id))).all()
    staged = await load_output(factory,state.current_run_id)
    if (staged is None or metric_rows(rows) != staged['rows'] or len(rows) != result['rows_loaded']
        or sorted(row.clinic_id for row in rows) != state.clinic_ids
        or any(row.run_id != state.current_run_id or row.publication_generation != state.generation for row in rows)):
        raise PublicationUnavailable('Publication unavailable')
    return {'publication':result,'rows':metric_rows(rows)}
