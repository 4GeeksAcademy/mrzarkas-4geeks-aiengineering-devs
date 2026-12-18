import asyncio
import copy
import json
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.telemetry import storage
from app.telemetry.repository import insert_rows
from app.telemetry.storage_schemas import StorageResult
from app.telemetry.validation import validate_events
from test_telemetry_context import telemetry
from test_telemetry import event
from test_telemetry_storage_mapping import example


@pytest.mark.parametrize('valid_count,invalid_count', [(5, 0), (3, 2), (0, 4)])
def test_http_partial_batches_keep_exact_ack_and_store_only_valid_rows(telemetry, valid_count, invalid_count):
    _, request = telemetry
    context = request('/telemetry/context', {'clinicId': None}).json()
    raw = [event(context) for _ in range(valid_count)] + [None] * invalid_count
    response = request('/telemetry/events', {'events': raw}, {'X-Telemetry-Context': context['contextToken']})
    assert response.status_code == 200
    assert response.json() == {'received': valid_count + invalid_count, 'stored': valid_count, 'rejected': invalid_count}
    assert len(request.stored_rows) == valid_count
    assert response.headers['cache-control'] == 'no-store'


@pytest.mark.parametrize('valid_count,invalid_count', [(5, 0), (3, 2), (0, 4)])
def test_internal_result_counts_after_persistence(monkeypatch, valid_count, invalid_count):
    committed = []
    async def persist(rows): committed.extend(rows)
    monkeypatch.setattr(storage, 'store_rows', persist)
    result = asyncio.run(storage.store_batch(validate_events([example()] * valid_count + [None] * invalid_count)))
    assert result == StorageResult(valid_count + invalid_count, valid_count, invalid_count)
    assert result.received == result.stored + result.rejected
    assert len(committed) == valid_count


@pytest.mark.parametrize('payload', [{}, {'events': None}, {'events': {}}, [], {'events': [None] * 21}, {'events': [None], 'extra': True}])
def test_invalid_envelope_has_no_insert(telemetry, payload):
    _, request = telemetry
    context = request('/telemetry/context', {'clinicId': None}).json()
    response = request('/telemetry/events', payload, {'X-Telemetry-Context': context['contextToken']})
    assert response.status_code == 422
    assert not request.stored_rows


def test_empty_batch_returns_zero_receipt_without_insert(telemetry):
    _, request = telemetry
    context = request('/telemetry/context', {'clinicId': None}).json()
    response = request('/telemetry/events', {'events': []}, {'X-Telemetry-Context': context['contextToken']})
    assert response.status_code == 200 and response.json() == {'received': 0, 'stored': 0, 'rejected': 0}
    assert not request.stored_rows


def test_json_errors_depth_and_stream_size_are_safe(telemetry):
    _, request = telemetry
    ctx = request('/telemetry/context', {'clinicId': None}).json()
    headers = {'X-Telemetry-Context': ctx['contextToken'], 'Content-Type': 'application/json'}
    for body in [b'{broken', b'[' * 2000 + b']' * 2000]:
        response = request('/telemetry/events', headers=headers, content=body)
        assert response.status_code == 422 and 'broken' not in response.text
    assert request('/telemetry/events', headers=headers, content=b'x' * (48 * 1024 + 1)).status_code == 413
    assert not request.stored_rows


def test_security_mismatch_prevents_all_writes_in_mixed_batch(telemetry):
    _, request = telemetry
    context = request('/telemetry/context', {'clinicId': None}).json()
    raw = event(context); wrong = copy.deepcopy(raw)
    wrong['userId'] = 'ps_' + 'f' * 64
    response = request('/telemetry/events', {'events': [raw, None, wrong]}, {'X-Telemetry-Context': context['contextToken']})
    assert response.status_code == 403 and not request.stored_rows


def test_storage_error_never_returns_success_or_database_details(telemetry, monkeypatch, caplog):
    async def failed(rows): raise storage.StorageUnavailable('Telemetry storage unavailable')
    monkeypatch.setattr(storage, 'store_rows', failed)
    _, request = telemetry
    context = request('/telemetry/context', {'clinicId': None}).json()
    response = request('/telemetry/events', {'events': [event(context)]}, {'X-Telemetry-Context': context['contextToken']})
    assert response.status_code == 503 and response.json() == {'detail': 'Telemetry storage unavailable'}
    assert 'stored=' not in caplog.text
    assert response.headers['cache-control'] == 'no-store'


@pytest.mark.parametrize('failure', ['connect', 'execute', 'commit', 'cancel'])
def test_transaction_cleanup_and_errors_are_not_acknowledged(monkeypatch, failure):
    lifecycle = []
    class Session:
        async def __aenter__(self):
            if failure == 'connect': raise OSError('synthetic-private-marker')
            lifecycle.append('open'); return self
        async def __aexit__(self, *exc): lifecycle.append('close')
        @asynccontextmanager
        async def begin(self):
            lifecycle.append('begin')
            try:
                yield
                if failure == 'commit': raise SQLAlchemyError('synthetic-private-marker')
            except BaseException:
                lifecycle.append('rollback'); raise
        async def execute(self, statement):
            if failure == 'cancel': raise asyncio.CancelledError()
            if failure == 'execute': raise SQLAlchemyError('synthetic-private-marker')
    monkeypatch.setattr(storage.database, 'SessionLocal', Session)
    async def persist(session, rows, received_at):
        await session.execute(None)
        return 0
    monkeypatch.setattr(storage, 'persist_idempotent', persist)
    with pytest.raises(asyncio.CancelledError if failure == 'cancel' else storage.StorageUnavailable) as error:
        asyncio.run(storage.store_batch(validate_events([example()])))
    assert 'synthetic-private-marker' not in str(error.value)
    if failure != 'connect':
        assert lifecycle == ['open', 'begin', 'rollback', 'close']


def test_missing_database_only_fails_when_valid_events_need_storage(monkeypatch):
    monkeypatch.setattr(storage.database, 'SessionLocal', None)
    assert asyncio.run(storage.store_batch(validate_events([None] * 4))) == StorageResult(4, 0, 4)
    with pytest.raises(storage.StorageUnavailable):
        asyncio.run(storage.store_batch(validate_events([example()])))


def test_bulk_repository_emits_one_multirow_statement_and_none_for_empty():
    async def run():
        session = AsyncMock()
        from app.telemetry.mapping import map_event
        rows = [map_event(value) for value in validate_events([example()] * 5).events]
        await insert_rows(session, rows)
        assert session.execute.await_count == 1
        statement = session.execute.call_args.args[0]
        compiled = str(statement)
        assert compiled.count('INSERT INTO') == 1 and 'timestamp_m4' in compiled
        session.reset_mock()
        await insert_rows(session, [])
        session.execute.assert_not_awaited()
    asyncio.run(run())


def test_storage_success_waits_for_commit_before_result(monkeypatch):
    lifecycle = []
    class Session:
        async def __aenter__(self): return self
        async def __aexit__(self, *exc): lifecycle.append('close')
        @asynccontextmanager
        async def begin(self):
            yield
            lifecycle.append('commit')
        async def execute(self, statement): lifecycle.append('insert')
    monkeypatch.setattr(storage.database, 'SessionLocal', Session)
    async def persist(session, rows, received_at):
        await session.execute(None)
        return 0
    monkeypatch.setattr(storage, 'persist_idempotent', persist)
    result = asyncio.run(storage.store_batch(validate_events([example()] * 5)))
    assert lifecycle == ['insert', 'commit', 'close'] and result.stored == 5


def test_no_telemetry_update_delete_routes_and_separate_public_receipt():
    from app.main import app
    paths = app.openapi()['paths']
    assert set(paths['/telemetry/events']) == {'post'}
    assert not any({'patch', 'put', 'delete'} & operations.keys() for path, operations in paths.items() if path.startswith('/telemetry'))

    from app.telemetry.schemas import TelemetryReceipt
    schema = app.openapi()['components']['schemas']['TelemetryStorageReceipt']
    assert set(schema['required']) == {'received', 'stored', 'rejected'}
    assert schema['additionalProperties'] is False
    assert set(TelemetryReceipt.model_fields) == {'received'}
