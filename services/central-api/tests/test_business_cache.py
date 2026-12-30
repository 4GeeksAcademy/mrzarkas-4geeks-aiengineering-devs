"""Content identity, persistent Prefect caching and independent execution evidence."""
from copy import deepcopy
from datetime import timedelta

import pytest

from healthcore_business_performance.computation_cache import cache_key_fn, input_identity, validate_pack
from healthcore_business_performance.metrics import MetricsInvalid, calculate_metrics
from test_business_metrics import golden, rehash


def identity_snapshot():
    value = golden()
    value['reference'].update(snapshot_hash='source-manifest', extraction_version='synthetic-business-extraction-v1')
    return value


def test_key_excludes_run_identity_and_input_order_but_tracks_source_content():
    original = identity_snapshot()
    identity = input_identity(original)
    key = cache_key_fn(None, {'identity': identity, 'run_id': 'one'})
    reordered = deepcopy(original)
    reordered['inputs'].reverse()
    reordered['reference']['run_id'] = 'another-run'
    assert cache_key_fn(None, {'identity': input_identity(rehash(reordered))}) == key
    for field in ('source_instance','environment','country','input_hash','snapshot_hash','catalogue_digest',
                  'policy_hash','extraction_version','calculation_version','period'):
        changed = dict(identity, **{field: 'different'})
        assert cache_key_fn(None, {'identity': changed}) != key


def test_aggregate_integrity_rejects_corruption_and_currency_scope():
    snapshot = identity_snapshot()
    pack = calculate_metrics(snapshot)
    assert validate_pack(snapshot, pack) == pack
    for field, value in [('total_supply_cost','999'),('currency','GBP'),('supply_consumption_count',True)]:
        altered = deepcopy(pack)
        altered['rows'][0][field] = value
        with pytest.raises(MetricsInvalid, match='CACHE_RESULT_INVALID'):
            validate_pack(snapshot, altered)


def test_task_has_one_hour_cache_and_persists_only_calculation(tmp_path, monkeypatch):
    from healthcore_business_performance import orchestration
    monkeypatch.setenv('BPP_CACHE_DIRECTORY', str(tmp_path))
    configured = orchestration.cached_calculation(input_identity(identity_snapshot()))
    assert configured.cache_key_fn == cache_key_fn and configured.cache_expiration == timedelta(hours=1)
    assert configured.persist_result is True and configured.result_serializer == 'json'
    assert configured.cache_policy.key_storage == tmp_path/'test/US/keys'
    assert not orchestration.load_task.persist_result and not orchestration.transform_task.persist_result


@pytest.mark.integration
def test_real_flow_cache_hit_keeps_new_run_checkpoints_publication_and_diagnostics(monkeypatch, tmp_path):
    import asyncio
    from datetime import UTC, date, datetime
    from uuid import UUID
    from sqlalchemy import select
    from app.reporting.models import MonthlyClinicSupplyPerformance as Monthly
    from healthcore_business_performance import cli, clock, jobs
    from healthcore_business_performance.observability import read_diagnostics
    from healthcore_business_performance.publication import read_publication
    from healthcore_business_performance.transformation import load_output
    from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
    from test_business_publication_integration import prepared
    from test_business_subflows import local_test

    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, _ = await prepared(factory, 'US', 2)
            await jobs.register_control(factory, request['control'])
            monkeypatch.setattr(clock, 'now', lambda: datetime(2027,3,1,tzinfo=UTC))
            results = []
            for key in ('cache-first','cache-second'):
                code, value = await cli.run(factory, 'test', 'US', month_start=date(2027,2,1), key=key)
                assert code == 0
                results.append(UUID(value['run_id']))
            first, second = results
            assert first != second
            assert (await load_output(factory, first))['rows'] == (await load_output(factory, second))['rows']
            assert (await read_publication(factory, second))['generation'] == (await read_publication(factory, first))['generation']+1
            for run_id, expected in ((first,False),(second,True)):
                rows = await read_diagnostics(factory, run_id, environment='test', country='US')
                compute = next(row for row in rows if row['task_name']=='calculate-business-metrics')
                assert compute['cache_hit'] is expected and compute['status']=='Completed' and compute['origin']=='CLI'
                assert next(row for row in rows if row['task_name']=='evaluate-business-publication')['status']=='Completed'
                assert await read_diagnostics(factory, run_id, environment='test', country='UK') == []
            async with factory() as session:
                assert len((await session.scalars(select(Monthly))).all()) == 1
        finally:
            await cleanup_reporting_database(engine)
    monkeypatch.setenv('BPP_CACHE_DIRECTORY',str(tmp_path))
    local_test(run)


@pytest.mark.integration
def test_child_retry_budget_is_not_multiplied_by_transform_task(monkeypatch, tmp_path):
    import asyncio
    from datetime import UTC, datetime
    from uuid import uuid4
    from app.reporting.models import ReportingRequest
    from healthcore_business_performance import clock, jobs, orchestration, requests
    from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
    from test_business_liveness import register
    from test_business_publication_integration import prepared
    from test_business_subflows import local_test
    async def run():
        engine, factory=await fresh_reporting_database(monkeypatch)
        try:
            request,_=await prepared(factory,'US',2)
            run_id=uuid4()
            await register(factory,run_id)
            await jobs.register_control(factory,request['control'])
            monkeypatch.setattr(clock,'now',lambda:datetime(2027,3,1,tzinfo=UTC))
            calls=[]
            def unavailable(snapshot):
                calls.append(True)
                raise ConnectionError('SYNTHETIC_CALCULATION_IO_FAILURE')
            monkeypatch.setattr(orchestration,'calculate_metrics',unavailable)
            assert await jobs.process_once(factory,'test',run_id=run_id,executor=orchestration.execute)
            assert len(calls)==3
            async with factory() as session:
                row=await session.get(ReportingRequest,run_id)
                assert row.status=='Pending' and row.attempts==1
            status=await requests.run_status(factory,'test',{'US'},run_id=run_id)
            assert status['records_processed']==4
        finally:
            await cleanup_reporting_database(engine)
    monkeypatch.setenv('BPP_CACHE_DIRECTORY',str(tmp_path))
    local_test(run)
