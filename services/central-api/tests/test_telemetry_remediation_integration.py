"""Durable reconciliation and independently calculated technical golden data."""
import asyncio
import copy
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest

from httpx import ASGITransport, AsyncClient
from sqlalchemy import event as sql_event, func, select, text

from app.auth.security import create_access_token
from app.main import app
from app.telemetry import analysis, report, router, storage
from app.telemetry.mapping import map_event
from app.telemetry.models import TelemetryIngestion, TelemetryRecord
from app.telemetry.validation import validate_events
from test_telemetry_storage_integration import connection, rows_for
from test_telemetry_storage_mapping import example

pytestmark = pytest.mark.integration


def test_concurrent_retries_conflicts_receipt_and_restart(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        raw = example('frontend_timing_measured')
        raw['properties'].update(metric='cls', value=0.125)
        before = datetime.now(UTC)
        try:
            batch = validate_events([raw, raw])
            values = await asyncio.gather(*(storage.store_batch(batch) for _ in range(6)))
            assert all(value.stored == 2 and value.rejected == 0 for value in values)
            assert len(await rows_for(factory, [raw['eventId']])) == 1
            async with factory() as session:
                metadata = await session.get(TelemetryIngestion, UUID(raw['eventId']))
                assert before <= metadata.received_at <= datetime.now(UTC)
            # Brand-new engine/pool models a restarted service; durable identity survives.
            await engine.dispose()
            engine, factory, _ = connection(monkeypatch)
            retry = await storage.store_batch(validate_events([raw]))
            assert retry.stored == 1 and len(await rows_for(factory, [raw['eventId']])) == 1
            changed = copy.deepcopy(raw)
            changed['properties']['value'] = 0.5
            fresh = example()
            result = await storage.store_batch(validate_events([changed, fresh, None]))
            assert (result.received, result.stored, result.rejected) == (3, 1, 2)
            assert (await rows_for(factory, [raw['eventId']]))[0].value == 0.125
            assert len(await rows_for(factory, [fresh['eventId']])) == 1
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_historical_adoption_does_not_invent_receipt_or_remove_copies(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        raw = example()
        row = map_event(validate_events([raw]).events[0])
        try:
            async with factory() as session, session.begin():
                from app.telemetry.repository import insert_rows
                await insert_rows(session, [row, row])
            result = await storage.store_batch(validate_events([raw]))
            assert result.stored == 1
            assert len(await rows_for(factory, [raw['eventId']])) == 2
            async with factory() as session:
                assert (await session.get(TelemetryIngestion, UUID(raw['eventId']))).received_at is None
            conflict = example()
            one = map_event(validate_events([conflict]).events[0])
            two = dict(one, message='Synthetic conflicting historical fact')
            async with factory() as session, session.begin():
                await insert_rows(session, [one, two])
            result = await storage.store_batch(validate_events([conflict]))
            assert result.stored == 0 and result.rejected == 1
            assert len(await rows_for(factory, [conflict['eventId']])) == 2
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_commit_timeout_and_overlapping_opposite_batches_are_idempotent(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        first, second = example(), example()
        try:
            async def submit(raws):
                return await storage.store_batch(validate_events(raws))
            results = await asyncio.gather(submit([first, second]), submit([second, first]))
            assert all(value.stored == 2 for value in results)
            assert len(await rows_for(factory, [first['eventId'], second['eventId']])) == 2
            raw = example()
            real = storage.store_rows
            async def committed_but_timed_out(rows):
                await real(rows)
                raise storage.StorageUnavailable('Unknown commit outcome')
            monkeypatch.setattr(storage, 'store_rows', committed_but_timed_out)
            with pytest.raises(storage.StorageUnavailable):
                await submit([raw])
            assert len(await rows_for(factory, [raw['eventId']])) == 1
            monkeypatch.setattr(storage, 'store_rows', real)
            assert (await submit([raw])).stored == 1
            assert len(await rows_for(factory, [raw['eventId']])) == 1
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_writer_permissions_and_transactional_ledger_rollback(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        role = 'telemetry_rem_writer_' + uuid4().hex
        raw = example()
        try:
            async with engine.begin() as conn:
                await conn.execute(text(f'CREATE ROLE {role} NOLOGIN'))
                await conn.execute(text(f'GRANT USAGE ON SCHEMA public TO {role}'))
                await conn.execute(text(f'GRANT SELECT, INSERT ON telemetry_events, telemetry_ingestion TO {role}'))
                denied = await conn.scalar(text(
                    "SELECT has_table_privilege(:role,'telemetry_ingestion','UPDATE') "
                    "OR has_table_privilege(:role,'telemetry_ingestion','DELETE')"), {'role': role})
                assert denied is False
            from app.telemetry.repository import persist_idempotent
            row = map_event(validate_events([raw]).events[0])
            async with factory() as session, session.begin():
                await session.execute(text(f'SET LOCAL ROLE {role}'))
                assert await persist_idempotent(session, [row], datetime.now(UTC)) == 0
            assert len(await rows_for(factory, [raw['eventId']])) == 1
            rollback = example()
            async with factory() as session:
                await persist_idempotent(session, [map_event(validate_events([rollback]).events[0])], datetime.now(UTC))
                await session.rollback()
            async with factory() as session:
                assert await session.get(TelemetryIngestion, UUID(rollback['eventId'])) is None
            assert await rows_for(factory, [rollback['eventId']]) == []
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_persisted_golden_metrics_sql_windows_empty_scope_and_real_http(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        # Pick a wholly empty interval before previous QA facts. This keeps the
        # test rerunnable without mutating/deleting append-only test events.
        async with factory() as session:
            earliest = await session.scalar(select(func.min(TelemetryRecord.timestamp)))
        start = (earliest or datetime(2026, 7, 4, tzinfo=UTC)).astimezone(UTC).replace(
            hour=0, minute=0, second=0, microsecond=0) - timedelta(days=3)
        end = start + timedelta(days=2)
        day_one, day_two = start.date().isoformat(), (start + timedelta(days=1)).date().isoformat()
        statements = []
        def observe(conn, cursor, statement, parameters, context, executemany):
            if statement.startswith('SELECT telemetry_events'):
                statements.append(statement)
        sql_event.listen(engine.sync_engine, 'before_cursor_execute', observe)
        try:
            # Hand-calculated fixture: day1 health:2 requests,1 failure, mean20ms.
            # day2 status:1 request,0 failures,50ms. End-exclusive/foreign rows excluded.
            dataset = [('api_request_completed', start, {'route': 'health', 'durationMs': 10, 'statusCode': 200}),
                       ('api_request_completed', start + timedelta(hours=2), {'route': 'health', 'durationMs': 30, 'statusCode': 500}),
                       ('api_request_completed', start + timedelta(days=1), {'route': 'status', 'durationMs': 50, 'statusCode': 200}),
                       ('application_error_observed', start, {}),
                       ('navigation_viewed', start, {}),
                       ('api_request_completed', end, {'route': 'health', 'durationMs': 999, 'statusCode': 500})]
            raws = []
            for name, at, properties in dataset:
                raw = example(name)
                raw['timestamp'] = at.isoformat()
                raw['properties'].update(properties, jurisdiction=None, environment='test')
                # Golden SQL fixtures isolate reporting from domain schema defaults.
                row = map_event(validate_events([raw]).events[0])
                raws.append(row)
            foreign = dict(raws[0], tags=dict(raws[0]['tags'], eventId=str(uuid4()), jurisdiction='UK'))
            async with factory() as session, session.begin():
                from app.telemetry.repository import insert_rows
                await insert_rows(session, raws + [raws[0], foreign])
            monkeypatch.setattr(router, 'report_cache', report.ReportCache())
            headers = {'Authorization': 'Bearer ' + create_access_token(uuid4(), 'technology')}
            async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
                response = await client.get('/telemetry/report', params={'start_date': start.isoformat(), 'end_date': end.isoformat()}, headers=headers)
                assert response.status_code == 200
                value = response.json()['metrics']
                assert value['api_latency_per_day'] == [
                    {'date': day_one, 'route': 'health', 'mean_duration_ms': 20.0, 'count': 2},
                    {'date': day_two, 'route': 'status', 'mean_duration_ms': 50.0, 'count': 1}]
                assert sum(row['count'] for row in value['events_per_day']) == 5
                api = [row for row in value['error_rate_by_type'] if row['event_type'] == 'api_request_completed']
                assert api == [
                    {'date': day_one, 'event_type': 'api_request_completed', 'errors': 1, 'total': 2, 'error_rate': 0.5},
                    {'date': day_two, 'event_type': 'api_request_completed', 'errors': 0, 'total': 1, 'error_rate': 0.0}]
                count = len(statements)
                assert (await client.get('/telemetry/report', params={'start_date': start.isoformat(), 'end_date': end.isoformat()}, headers=headers)).json() == response.json()
                assert len(statements) == count
            assert len(statements) == 3
            assert all('timestamp >=' in sql and 'timestamp <' in sql and 'event_type IN' in sql for sql in statements)
            async with factory() as session:
                assert await analysis.events_per_day(session, start - timedelta(days=2), start - timedelta(days=1), 'test') == []
                assert await analysis.error_rate_by_type(session, start, end, 'development') == []
                assert await analysis.api_latency_per_day(session, start, end, 'development') == []
        finally:
            await engine.dispose()
    asyncio.run(run())
