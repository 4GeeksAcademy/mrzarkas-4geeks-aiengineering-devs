"""Explicit local synthetic runtime, isolated Prefect home, no Cloud/deployment."""
import argparse
import asyncio
import json
import tempfile
from datetime import UTC, datetime

from sqlalchemy.engine import make_url

from app.core.config import get_settings
from healthcore_business_performance.calendar import monthly_deadlines
from healthcore_business_performance.scheduler import CRON, CalendarUnavailable, enqueue_monthly, scheduled_windows


def plan(now):
    windows = scheduled_windows(now)
    deadlines = monthly_deadlines(now.astimezone(UTC).date().replace(day=1))
    return dict(cron=CRON, timezone='UTC', calendar='reference2027-20261217',
        windows=[dict(month_start=start.isoformat(), month_end=end.isoformat()) for start, end in windows],
        regional_deadlines={key:value.isoformat() for key,value in deadlines['regional'].items()},
        global_deadline=deadlines['global_deadline'].isoformat())


async def tick(country):
    from app.db import session as database
    from healthcore_business_performance import clock, jobs
    from healthcore_business_performance.orchestration import execute
    settings = get_settings()
    try:
        await enqueue_monthly(database.SessionLocal, settings.app_environment, country, clock.now())
    except CalendarUnavailable:
        # Existing durable requests may still be recovered; never schedule a new year.
        print(json.dumps(dict(status='Blocked', error_code='CALENDAR_YEAR_UNAVAILABLE')))
    return await jobs.process_once(database.SessionLocal, settings.app_environment, country=country, executor=execute)


async def run(country, once):
    while True:
        try:
            claimed = await tick(country)
        except Exception:
            print(json.dumps(dict(status='Failed', error_code='LOCAL_RUNTIME_UNAVAILABLE')))
            if once:
                raise RuntimeError('LOCAL_RUNTIME_UNAVAILABLE') from None
            claimed = False
        if once:
            print(json.dumps(dict(status='Dispatched' if claimed else 'Idle', country=country)))
            return
        await asyncio.sleep(.1 if claimed else 15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', action='store_true')
    parser.add_argument('--at', help='UTC-aware ISO instant; plan only')
    parser.add_argument('--country', choices=('US', 'UK'))
    parser.add_argument('--once', action='store_true', help='One scheduling/dispatch tick')
    args = parser.parse_args()
    if args.at and not args.plan:
        parser.error('--at is permitted only with --plan')
    if args.plan:
        now = datetime.fromisoformat(args.at) if args.at else datetime.now(UTC)
        try:
            print(json.dumps(plan(now), sort_keys=True))
        except CalendarUnavailable:
            print(json.dumps(dict(status='Blocked', error_code='CALENDAR_YEAR_UNAVAILABLE')))
            raise SystemExit(2) from None
        return
    if args.country is None:
        parser.error('--country required for a regional runtime')
    settings = get_settings()
    if (settings.app_environment not in ('development', 'test') or not settings.database_url
            or make_url(settings.require_database_url()).host not in ('127.0.0.1', 'localhost', '::1')):
        parser.error('Local loopback PostgreSQL and development/test required')
    # Import Prefect only after selecting a private scratch home. No .env modification.
    import os
    with tempfile.TemporaryDirectory(prefix='hc-prefect-local-') as home:
        old_home = os.environ.get('PREFECT_HOME')
        os.environ['PREFECT_HOME'] = home
        try:
            from prefect import settings as ps
            with ps.temporary_settings(updates={ps.PREFECT_HOME:home, ps.PREFECT_API_URL:None,
                    ps.PREFECT_API_KEY:None, ps.PREFECT_SERVER_ANALYTICS_ENABLED:False,
                    ps.PREFECT_LOGGING_TO_API_ENABLED:False, ps.PREFECT_RESULTS_PERSIST_BY_DEFAULT:False,
                    ps.PREFECT_LOGGING_LOG_PRINTS:False, ps.PREFECT_SERVER_EPHEMERAL_ENABLED:True}):
                asyncio.run(run(args.country, args.once))
        finally:
            from prefect.server.api.server import SubprocessASGIServer
            SubprocessASGIServer().stop()
            if old_home is None:os.environ.pop('PREFECT_HOME', None)
            else:os.environ['PREFECT_HOME'] = old_home


if __name__ == '__main__':
    main()
