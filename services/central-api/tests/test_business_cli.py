"""CLI returns success only after a scoped durable publication is confirmed."""
import asyncio
from datetime import UTC, date, datetime
from uuid import uuid4

import pytest

from healthcore_business_performance import cli


def test_month_parser_and_previous_month_utc_boundaries():
    assert cli.calendar_month('2027-08-01') == date(2027, 8, 1)
    assert cli.previous_month(datetime(2027, 1, 1, tzinfo=UTC)) == date(2026, 12, 1)
    for invalid in ('2027-02-29', '2027-08-02', '2027-13-01', '2027-8-01'):
        with pytest.raises(Exception):
            cli.calendar_month(invalid)


def test_cli_usage_requires_regional_scope_before_runtime_access(monkeypatch):
    monkeypatch.delenv('BPP_COUNTRY', raising=False)
    for args in ([], ['--country', 'US', '--idempotency-key', 'invalid key'],
                 ['--country', 'US', '--run-id', str(uuid4()), '--idempotency-key', 'key']):
        with pytest.raises(SystemExit) as error:
            cli.main(args)
        assert error.value.code == 2


def test_explicit_regional_configuration_can_supply_default_country(monkeypatch):
    from healthcore_business_performance import orchestration
    monkeypatch.setenv('BPP_COUNTRY','US')
    monkeypatch.setattr(orchestration,'require_local_runtime',lambda:None)
    captured=[]
    async def run(factory,environment,country,**kwargs):
        captured.append(country)
        return 0,{'status':'Completed'}
    monkeypatch.setattr(cli,'run',run)
    assert cli.main(['--month-start','2027-08-01'])==0 and captured==['US']
    monkeypatch.setenv('BPP_COUNTRY','unknown')
    with pytest.raises(SystemExit) as error:
        cli.main([])
    assert error.value.code==2


@pytest.mark.parametrize('final,marker,expected', [('Completed', {'rows_loaded': 1}, 0),
                                                 ('Incomplete', None, 1), ('Completed', None, 1)])
def test_dispatcher_is_reused_and_marker_controls_success(monkeypatch, final, marker, expected):
    from healthcore_business_performance import jobs, publication, requests
    run_id, calls = uuid4(), []
    async def submit(factory, environment, actor, key, payload):
        assert payload.month_start == date(2027, 8, 1) and payload.country == 'US'
        calls.append(('submit', key))
        return {'run_id': run_id}
    async def status(*args, **kwargs):
        return {'status': final if any(row[0] == 'dispatch' for row in calls) else 'Pending',
                'records_processed': 4, 'error_code': 'SOURCE_INCOMPLETE'}
    async def read(*args):
        return marker if any(row[0] == 'dispatch' for row in calls) else None
    async def process(factory, environment, **kwargs):
        assert kwargs['run_id'] == run_id and kwargs['country'] == 'US'
        assert kwargs['executor'].__name__ == 'execute'
        calls.append(('dispatch', kwargs['run_id']))
        return True
    monkeypatch.setattr(requests, 'submit', submit)
    monkeypatch.setattr(requests, 'run_status', status)
    monkeypatch.setattr(publication, 'read_publication', read)
    monkeypatch.setattr(jobs, 'process_once', process)
    code, result = asyncio.run(cli.run(None, 'test', 'US', month_start=date(2027, 8, 1)))
    assert code == expected and result['run_id'] == str(run_id)
    assert len(calls) == 2 and calls[0] == ('submit', 'cli-US-2027-08-01')
    if expected == 0:
        assert result['records_processed'] == 4 and result['records_loaded'] == 1


def test_cli_does_not_redispatch_a_valid_publication(monkeypatch):
    from healthcore_business_performance import jobs, publication, requests
    async def submit(*args): return {'run_id': uuid4()}
    async def status(*args, **kwargs): return {'status': 'Completed', 'records_processed': 4}
    async def read(*args): return {'rows_loaded': 1}
    async def forbidden(*args, **kwargs): raise AssertionError('Already published run must not dispatch')
    monkeypatch.setattr(requests, 'submit', submit)
    monkeypatch.setattr(requests, 'run_status', status)
    monkeypatch.setattr(publication, 'read_publication', read)
    monkeypatch.setattr(jobs, 'process_once', forbidden)
    assert asyncio.run(cli.run(None, 'test', 'US', month_start=date(2027, 8, 1)))[0] == 0


@pytest.mark.integration
@pytest.mark.parametrize('country', ['US', 'UK'])
def test_real_cli_dispatches_prefect_and_replays_confirmed_publication(monkeypatch, country):
    from healthcore_business_performance import clock, jobs
    from healthcore_business_performance.publication import read_month, read_publication
    from reporting_test_database import cleanup_reporting_database, fresh_reporting_database
    from test_business_publication_integration import prepared
    from test_business_subflows import local_test

    async def execute():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, cost = await prepared(factory, country, 2)
            await jobs.register_control(factory, request['control'])
            monkeypatch.setattr(clock, 'now', lambda: datetime(2027, 3, 1, tzinfo=UTC))
            first_code, first = await cli.run(factory, 'test', country, month_start=date(2027, 2, 1))
            assert first_code == 0 and first['status'] == 'Completed'
            run_id = __import__('uuid').UUID(first['run_id'])
            marker = await read_publication(factory, run_id)
            report = await read_month(factory, country=country, month_start=date(2027, 2, 1))
            assert marker['rows_loaded'] == 1 and first['records_processed'] == 4
            assert __import__('decimal').Decimal(report['rows'][0]['total_supply_cost']) == cost
            assert report['rows'][0]['currency'] == ('USD' if country == 'US' else 'GBP')
            assert await cli.run(factory, 'test', country, month_start=date(2027, 2, 1)) == (first_code, first)
            assert await read_publication(factory, run_id) == marker
        finally:
            await cleanup_reporting_database(engine)
    local_test(execute)


@pytest.mark.integration
def test_exact_root_cli_from_installed_wheel_preserves_telemetry(monkeypatch, tmp_path):
    import json
    import os
    import subprocess
    import sys
    import sysconfig
    from pathlib import Path
    from prefect.settings import get_current_settings
    from sqlalchemy import select
    from app.telemetry.models import TelemetryRecord
    from healthcore_business_performance import jobs
    from healthcore_business_performance.publication import read_month
    from reporting_test_database import cleanup_reporting_database, fresh_reporting_database
    from test_business_publication_integration import prepared
    from test_business_subflows import local_test

    # The isolated QA runner supplies a freshly built/installed central API wheel.
    # No workspace src path may be substituted for that installed artifact.
    runtime = Path(os.environ.get('HC_BPP_INSTALLED_RUNTIME') or sysconfig.get_path('purelib'))
    assert (runtime/'healthcore_business_performance/cli.py').exists(), 'Refresh the existing central API installation'
    clock_dir = tmp_path/'qa_clock'
    clock_dir.mkdir()
    (clock_dir/'sitecustomize.py').write_text(
        "from datetime import UTC, datetime\n"
        "from app.core.config import Settings\nSettings.model_config['env_file']=None\n"
        "from healthcore_business_performance import clock\n"
        "clock.now=lambda:datetime(2027,3,1,tzinfo=UTC)\n")

    async def execute():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, cost = await prepared(factory, 'US', 2)
            await jobs.register_control(factory, request['control'])
            query = select(TelemetryRecord.id, TelemetryRecord.timestamp,
                           TelemetryRecord.event_type, TelemetryRecord.tags).order_by(TelemetryRecord.id)
            async with factory() as session:
                before = (await session.execute(query)).all()
            env = dict(os.environ, PYTHONPATH=os.pathsep.join((str(clock_dir), str(runtime))),
                DATABASE_URL=engine.url.render_as_string(hide_password=False),
                PREFECT_API_URL=get_current_settings().api.url,
                PREFECT_API_KEY='', PREFECT_HOME=str(tmp_path/'prefect'),
                PREFECT_SERVER_ANALYTICS_ENABLED='false', PREFECT_LOGGING_TO_API_ENABLED='false',
                PREFECT_RESULTS_PERSIST_BY_DEFAULT='false', TELEMETRY_ENABLED='false')
            root = Path(__file__).resolve().parents[3]
            command = [sys.executable, 'data/pipelines/pipeline.py', '--country', 'US',
                       '--month-start', '2027-02-01', '--idempotency-key', 'exact-root-cli']
            result = await asyncio.to_thread(subprocess.run, command, cwd=root, env=env,
                                             capture_output=True, text=True, timeout=120)
            assert result.returncode == 0, 'Configured root CLI did not confirm publication'
            value = json.loads(result.stdout.strip().splitlines()[-1])
            assert value['status'] == 'Completed' and value['records_processed'] == 4
            report = await read_month(factory, country='US', month_start=date(2027, 2, 1))
            assert __import__('decimal').Decimal(report['rows'][0]['total_supply_cost']) == cost
            assert report['rows'][0]['supply_consumption_count'] == 1
            assert report['rows'][0]['critical_stockout_count'] == 1
            assert report['rows'][0]['expiry_risk_count'] == 1
            async with factory() as session:
                assert (await session.execute(query)).all() == before
        finally:
            await cleanup_reporting_database(engine)
    local_test(execute)
