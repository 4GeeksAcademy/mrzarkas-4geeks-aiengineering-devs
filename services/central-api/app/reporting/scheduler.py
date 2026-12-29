"""Local monthly scheduling; durable identity and existing window exclusion."""
from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError

from app.reporting.models import ReportingRequest
from app.telemetry.source_closure import CALENDAR, digest

CRON = '15 0 1 * *'


class CalendarUnavailable(ValueError):
    pass


def previous_month(start):
    return (start - timedelta(days=1)).replace(day=1)


def scheduled_windows(now):
    """Catch up this trigger month only, never infer a missing calendar year."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError('UTC-aware scheduler clock required')
    now = now.astimezone(UTC)
    if now.year != 2027:
        raise CalendarUnavailable('CALENDAR_YEAR_UNAVAILABLE')
    trigger = datetime(now.year, now.month, 1, 0, 15, tzinfo=UTC)
    if now < trigger:
        return ()
    end = trigger.date()
    result = []
    for _ in range(2):
        start = previous_month(end)
        if start.year == 2027:
            result.append((start, end))
        end = start
    return tuple(result)


async def enqueue_monthly(factory, environment, country, now):
    if environment not in ('development', 'test') or country not in ('US', 'UK'):
        raise ValueError('Synthetic regional scheduling required')
    windows = scheduled_windows(now)
    trigger_month = now.astimezone(UTC).date().replace(day=1)
    receipts = []
    for start, end in windows:
        key = digest(['scheduled', CALENDAR, environment, country, trigger_month.isoformat(), start.isoformat()])
        parameters = digest([country, start.isoformat(), end.isoformat(), 'scheduled', CALENDAR])
        try:
            async with factory() as session, session.begin():
                old = await session.scalar(select(ReportingRequest).where(ReportingRequest.key_hash == key))
                if old is not None:
                    receipts.append(old.run_id)
                    continue
                # The partial unique index also arbitrates manual/scheduled races.
                await session.execute(insert(ReportingRequest).values(run_id=uuid4(), key_hash=key,
                    parameter_hash=parameters, environment=environment, country=country,
                    month_start=start, month_end=end, mode='scheduled', status='Pending',
                    created_at=func.clock_timestamp(), next_attempt_at=func.clock_timestamp(),
                    attempts=0, records_processed=0, records_loaded=0)
                    .on_conflict_do_nothing(index_elements=[ReportingRequest.key_hash]))
                receipts.append(await session.scalar(select(ReportingRequest.run_id).where(ReportingRequest.key_hash == key)))
        except IntegrityError:
            # Busy manual window: retry the scheduler tick after it becomes terminal.
            continue
    return tuple(receipts)
