"""Real child flows preserve Part2 outputs and recover durable load checkpoints."""
import asyncio
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from prefect import flow, settings as ps
from prefect.client.orchestration import get_client
from prefect.testing.utilities import prefect_test_harness
from sqlalchemy import func, select, update

from healthcore_business_performance import clock, jobs, orchestration
from healthcore_business_performance.extraction import load_snapshot
from app.reporting.models import ReportingRequest
from healthcore_business_performance.observability import inspect_run
from healthcore_business_performance.publication import read_month, read_publication
from healthcore_business_performance.transformation import load_output
from reporting_test_database import cleanup_reporting_database, fresh_reporting_database
from test_business_liveness import register
from test_business_orchestration import subflow_tree
from test_business_publication_integration import prepared, publish


def local_test(run):
    with ps.temporary_settings(updates={ps.PREFECT_SERVER_ANALYTICS_ENABLED: False,
            ps.PREFECT_LOGGING_TO_API_ENABLED: False, ps.PREFECT_API_KEY: None,
            ps.PREFECT_RESULTS_PERSIST_BY_DEFAULT: False}):
        with prefect_test_harness():
            asyncio.run(run())


async def request_for(factory, country):
    request, _ = await prepared(factory, country, 2)
    baseline = await load_output(factory, request['run_id'])
    original = await publish(factory, request)
    request = dict(request, run_id=uuid4())
    await register(factory, request['run_id'])
    if country != 'US':
        async with factory() as session, session.begin():
            await session.execute(update(ReportingRequest).where(ReportingRequest.run_id == request['run_id'])
                .values(country=country))
    await jobs.register_control(factory, request['control'])
    return request, baseline, original


@pytest.mark.integration
@pytest.mark.parametrize('country', ['US', 'UK'])
def test_three_child_flows_match_part2_outputs_and_replay_generation(monkeypatch, country):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, baseline, old = await request_for(factory, country)
            monkeypatch.setattr(clock, 'now', lambda: datetime(2027,3,1,tzinfo=UTC))
            states = []
            async def execute(run_id):
                state = await orchestration.business_performance_flow(run_id, return_state=True)
                states.append(state)
                return await state.result(raise_on_failure=False)
            assert await jobs.process_once(factory, 'test', run_id=request['run_id'], executor=execute)
            assert states[-1].is_completed()
            async with get_client() as client:
                parents, children, tasks = await subflow_tree(client, states[-1].state_details.flow_run_id)
                for row in children:
                    assert str(row.parameters['run_id']) == str(request['run_id'])
                    if 'expected_records_processed' in row.parameters:
                        assert row.parameters['expected_records_processed'] == 4
                    else:
                        assert set(row.parameters) == {'run_id'}
            assert len(parents) == len(children) == len(tasks) == 3
            assert all(row.state.is_completed() for row in children + tasks)
            actual = await load_output(factory, request['run_id'])
            assert actual['rows'] == baseline['rows']
            assert actual['reference']['output_hash'] == baseline['reference']['output_hash']
            marker = await read_publication(factory, request['run_id'])
            assert marker['generation'] == old['generation'] + 1
            assert marker['output_hash'] == old['output_hash']
            before = await read_month(factory, country=country, month_start=request['month_start'].date())
            assert (await orchestration.execute(request['run_id']))['status'] == 'Completed'
            assert await read_publication(factory, request['run_id']) == marker
            assert await read_month(factory, country=country, month_start=request['month_start'].date()) == before
        finally:
            await cleanup_reporting_database(engine)
    local_test(run)


@pytest.mark.integration
def test_failed_load_child_recovers_part2_checkpoints_on_next_worker_attempt(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, baseline, old = await request_for(factory, 'US')
            run_id = request['run_id']
            monkeypatch.setattr(clock, 'now', lambda: datetime(2027,3,1,tzinfo=UTC))
            original = orchestration.publish_business_metrics
            calls = []
            async def unavailable(*args, **kwargs):
                calls.append(True)
                raise ConnectionError('Synthetic load connection unavailable')
            monkeypatch.setattr(orchestration, 'publish_business_metrics', unavailable)
            assert await jobs.process_once(factory, 'test', run_id=run_id, executor=orchestration.execute)
            snapshot = await load_snapshot(factory, run_id)
            output = await load_output(factory, run_id)
            assert snapshot['reference']['status'] == 'Extracted'
            assert output['reference']['output_hash'] == baseline['reference']['output_hash']
            assert await read_publication(factory, run_id) is None and len(calls) == 3
            info = await inspect_run(factory, run_id, environment='test', country='US')
            assert info['phase'] == 'Transformed' and info['request_status'] == 'Pending'
            assert info['executions'][0]['status'] == 'Failed'
            monkeypatch.setattr(orchestration, 'publish_business_metrics', original)
            async with factory() as session, session.begin():
                await session.execute(update(ReportingRequest).where(ReportingRequest.run_id == run_id)
                    .values(next_attempt_at=func.clock_timestamp()-timedelta(seconds=1)))
            assert await jobs.process_once(factory, 'test', run_id=run_id, executor=orchestration.execute)
            assert await load_snapshot(factory, run_id) == snapshot
            assert await load_output(factory, run_id) == output
            marker = await read_publication(factory, run_id)
            assert marker['generation'] == old['generation']+1
            info = await inspect_run(factory, run_id, environment='test', country='US')
            assert {row['status'] for row in info['executions']} == {'Failed','Completed'}
        finally:
            await cleanup_reporting_database(engine)
    local_test(run)


@pytest.mark.integration
def test_completed_child_without_publication_cannot_complete_parent(monkeypatch):
    @flow(name='synthetic-unconfirmed-load', persist_result=False, log_prints=False)
    async def unconfirmed(run_id):
        return 1
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, _, _ = await request_for(factory, 'US')
            monkeypatch.setattr(clock, 'now', lambda: datetime(2027,3,1,tzinfo=UTC))
            monkeypatch.setattr(orchestration, 'load_subflow', unconfirmed)
            assert await jobs.process_once(factory,'test',run_id=request['run_id'],executor=orchestration.execute)
            assert await read_publication(factory,request['run_id']) is None
            info=await inspect_run(factory,request['run_id'],environment='test',country='US')
            assert not info['publication_confirmed'] and info['phase']=='Transformed'
            assert info['request_status']=='Failed' and info['records_loaded']==0
            assert info['executions'][0]['status']=='Failed'
        finally:
            await cleanup_reporting_database(engine)
    local_test(run)


@pytest.mark.integration
def test_transform_subflow_rejects_an_inconsistent_extraction_count(monkeypatch):
    """BPP-FLOW-002: explicit count must match the durable source checkpoint."""
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, _, _ = await request_for(factory, 'US')
            monkeypatch.setattr(clock, 'now', lambda: datetime(2027,3,1,tzinfo=UTC))
            state = await orchestration.transform_subflow(request['run_id'], expected_records_processed=999, return_state=True)
            assert state.is_failed()
            value = await state.result(raise_on_failure=False)
            assert value['status'] == 'Incomplete' and value['error_code'] == 'SOURCE_OR_WINDOW_CONFLICT'
            assert await load_output(factory, request['run_id']) is None
            assert await read_publication(factory, request['run_id']) is None
        finally:
            await cleanup_reporting_database(engine)
    local_test(run)


@pytest.mark.integration
def test_coordinator_rejects_a_transformation_reference_for_another_run(monkeypatch):
    """BPP-FLOW-002/004: a different run reference must never reach loading."""
    @flow(name='synthetic-wrong-output-reference', persist_result=False, log_prints=False)
    async def other_run(run_id, *, expected_records_processed=None):
        return str(uuid4())
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, _, _ = await request_for(factory, 'US')
            monkeypatch.setattr(clock, 'now', lambda: datetime(2027,3,1,tzinfo=UTC))
            monkeypatch.setattr(orchestration, 'transform_subflow', other_run)
            state = await orchestration.business_performance_flow(request['run_id'], return_state=True)
            assert state.is_failed()
            value = await state.result(raise_on_failure=False)
            assert value['status'] == 'Incomplete' and value['error_code'] == 'SOURCE_OR_WINDOW_CONFLICT'
            assert await read_publication(factory, request['run_id']) is None
        finally:
            await cleanup_reporting_database(engine)
    local_test(run)


@pytest.mark.integration
def test_supply_subflows_execute_independently_with_durable_references(monkeypatch):
    """BPP-ARCH-002: each child runs as a top-level flow with explicit references."""
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, baseline, old = await request_for(factory, 'US')
            monkeypatch.setattr(clock, 'now', lambda: datetime(2027,3,1,tzinfo=UTC))
            run_id = request['run_id']
            extracted = await orchestration.extract_subflow(run_id, return_state=True)
            assert extracted.is_completed()
            processed = await extracted.result()
            assert processed == 4
            transformed = await orchestration.transform_subflow(run_id, expected_records_processed=processed, return_state=True)
            assert transformed.is_completed() and await transformed.result() == str(run_id)
            loaded = await orchestration.load_subflow(run_id, return_state=True)
            assert loaded.is_completed() and await loaded.result() == 1
            assert (await load_output(factory, run_id))['reference']['output_hash'] == baseline['reference']['output_hash']
            assert (await read_publication(factory, run_id))['generation'] == old['generation']+1
        finally:
            await cleanup_reporting_database(engine)
    local_test(run)
