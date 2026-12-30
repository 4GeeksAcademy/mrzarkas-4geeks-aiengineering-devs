"""Finite, trusted local CLI using the existing durable request dispatcher."""
import argparse
import asyncio
import json
import os
import re
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace
from uuid import NAMESPACE_URL, UUID, uuid5


def calendar_month(value):
    if not re.fullmatch(r'\d{4}-\d{2}-01', value):
        raise argparse.ArgumentTypeError('Use a first-of-month ISO date (YYYY-MM-01).')
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError('Invalid calendar month.') from None


def previous_month(now):
    return (now.astimezone(UTC).date().replace(day=1) - timedelta(days=1)).replace(day=1)


async def run(factory, environment, country, *, month_start=None, run_id=None, key=None):
    """Never bypass claim/lease/fencing or treat Dispatched as Completed."""
    from app.reporting.models import ReportingRequest
    from app.reporting.schemas import RunRequest
    from healthcore_business_performance import clock, jobs, requests
    from healthcore_business_performance.orchestration import execute
    from healthcore_business_performance.publication import read_publication

    if run_id is not None:
        async with factory() as session:
            stored = await session.get(ReportingRequest, run_id)
            if (stored is None or stored.environment != environment or stored.country != country
                    or month_start is not None and stored.month_start != month_start):
                raise ValueError('RUN_SCOPE_INVALID')
    else:
        month_start = month_start or previous_month(clock.now())
        payload = RunRequest(month_start=month_start, country=country)
        # A stable local operator identity is not a JWT or a new API permission.
        # Repeated CLI invocations intentionally recover the same request; an
        # explicit new key is required to request another terminal run.
        operator = SimpleNamespace(id=uuid5(NAMESPACE_URL, f'healthcore-cli|{environment}|{country}'))
        key = key or f'cli-{country}-{month_start.isoformat()}'
        receipt = await requests.submit(factory, environment, operator, key, payload)
        run_id = receipt['run_id']

    while True:
        value = await requests.run_status(factory, environment, {country}, run_id=run_id)
        marker = await read_publication(factory, run_id)
        if marker is not None:
            return 0, dict(run_id=str(run_id), status='Completed',
                records_processed=value['records_processed'], records_loaded=marker['rows_loaded'])
        if value['status'] in ('Completed', 'Incomplete', 'Failed'):
            return 1, dict(run_id=str(run_id), status='Failed' if value['status'] == 'Completed' else value['status'],
                error_code='PUBLICATION_UNCONFIRMED' if value['status'] == 'Completed' else value['error_code'])
        from healthcore_business_performance.execution_context import execution_origin
        token = execution_origin.set('CLI')
        try:
            claimed = await jobs.process_once(factory, environment, run_id=run_id, country=country, executor=execute)
        finally:
            execution_origin.reset(token)
        if not claimed:
            # Another CLI/API worker may own the same durable request. Poll its
            # status rather than starting a second flow or stealing its lease.
            await asyncio.sleep(.25)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--country', choices=('US', 'UK'), default=os.environ.get('BPP_COUNTRY'))
    parser.add_argument('--month-start', type=calendar_month)
    parser.add_argument('--run-id', type=UUID)
    parser.add_argument('--idempotency-key')
    args = parser.parse_args(argv)
    if args.country not in ('US', 'UK'):
        parser.error('An explicit --country is required for the regional local runtime.')
    if args.run_id is not None and args.idempotency_key is not None:
        parser.error('--run-id and --idempotency-key cannot be combined.')
    if args.idempotency_key is not None and not re.fullmatch(r'[A-Za-z0-9._:-]{1,128}', args.idempotency_key):
        parser.error('Invalid idempotency key.')
    try:
        # Preserve the existing local/private Prefect and development/test DB
        # guards. The configured environment owns its Prefect home; this entry
        # point does not load .env files or override credentials/Cloud settings.
        from app.core.config import Settings
        Settings.model_config['env_file'] = None
        from app.core.config import get_settings
        from healthcore_business_performance.orchestration import require_local_runtime
        factory = require_local_runtime()
        settings = get_settings()
    except Exception:
        print(json.dumps(dict(status='Blocked', error_code='LOCAL_RUNTIME_CONFIGURATION_REQUIRED')))
        return 2
    try:
        # Bound waiting/recovery without inventing a business availability SLA.
        # Cancellation reaches the existing dispatcher and its recovery handler.
        async def bounded():
            async with asyncio.timeout(1800):
                return await run(factory, settings.app_environment, args.country,
                    month_start=args.month_start, run_id=args.run_id, key=args.idempotency_key)
        code, result = asyncio.run(bounded())
    except KeyboardInterrupt:
        print(json.dumps(dict(status='Interrupted', error_code='WORKER_INTERRUPTED')))
        return 130
    except ValueError:
        print(json.dumps(dict(status='Blocked', error_code='RUN_SCOPE_INVALID')))
        return 2
    except Exception as error:
        from healthcore_business_performance.requests import PipelineRequestError
        code = 2 if isinstance(error, PipelineRequestError) and error.status_code == 422 else 1
        print(json.dumps(dict(status='Blocked' if code == 2 else 'Failed',
            error_code='UNSUPPORTED_REPORTING_REQUEST' if code == 2 else 'CLI_EXECUTION_UNAVAILABLE')))
        return code
    print(json.dumps(result, sort_keys=True))
    return code
