"""PostgreSQL16 integration, explicitly gated to an isolated synthetic database."""
import asyncio
import copy
import os
from decimal import Decimal
from urllib.parse import urlparse
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event as sql_event, select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import AsyncAdaptedQueuePool

from app.auth import security
from app.auth.security import create_access_token
from app.core.config import Settings
from app.db import session as database
from app.main import app
from app.telemetry import router, storage, incident_producer
from app.telemetry.models import TelemetryRecord
from app.telemetry.storage_schemas import StorageResult
from app.telemetry.validation import validate_events
from test_telemetry import event
from test_telemetry_storage_mapping import example
from test_telemetry_shared import shared

pytestmark = pytest.mark.integration


def isolated_url():
    value = os.getenv('TELEMETRY_STORAGE_TEST_DATABASE_URL', '')
    if not value:
        pytest.skip('TELEMETRY_STORAGE_TEST_DATABASE_URL required for isolated PostgreSQL tests')
    parsed = urlparse(value)
    if (os.getenv('HC_TELEMETRY_STORAGE_ISOLATED') != '1' or os.getenv('APP_ENVIRONMENT') != 'test'
            or parsed.hostname != '127.0.0.1' or parsed.path != '/telemetry_storage_upgrade'):
        raise AssertionError('Telemetry storage tests refuse non-isolated databases')
    return value


def connection(monkeypatch):
    # Explicitly use the application-compatible queue pool even when the legacy
    # regression runner adapts unrelated asyncio.run tests to NullPool.
    engine = create_async_engine(isolated_url(), poolclass=AsyncAdaptedQueuePool, pool_pre_ping=True)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(database, 'SessionLocal', factory)
    config = shared(Settings(_env_file=None).model_copy(update={'telemetry_enabled': True}))
    for module in (router, security, incident_producer):
        monkeypatch.setattr(module, 'get_settings', lambda: config)
    return engine, factory, config


async def rows_for(factory, event_ids):
    async with factory() as session:
        return list((await session.scalars(select(TelemetryRecord).where(
            TelemetryRecord.tags['eventId'].astext.in_(event_ids)))).all())


def test_real_schema_types_indexes_defaults_constraints_and_pool(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            async with engine.connect() as observer:
                assert (await observer.scalar(text('SHOW server_version'))).startswith('16.')
                columns = (await observer.execute(text(
                    "SELECT column_name, data_type, is_nullable, column_default FROM information_schema.columns "
                    "WHERE table_name='telemetry_events' ORDER BY ordinal_position"))).all()
                assert [row[0] for row in columns] == ['id', 'timestamp', 'service', 'event_type', 'level', 'value', 'message', 'tags']
                assert [row[1] for row in columns] == ['uuid', 'timestamp with time zone', 'text', 'text', 'text', 'numeric', 'text', 'jsonb']
                assert columns[0][3] == 'gen_random_uuid()' and columns[4][3] == "'info'::text"
                assert columns[7][3] == "'{}'::jsonb" and [r[2] for r in columns] == ['NO'] * 5 + ['YES', 'YES', 'NO']
                indexes = dict((await observer.execute(text(
                    "SELECT indexname,indexdef FROM pg_indexes WHERE tablename='telemetry_events'"))).all())
                assert 'USING btree (timestamp)' in indexes['ix_telemetry_events_timestamp'].replace('"', '')
                assert 'USING btree (event_type)' in indexes['ix_telemetry_events_event_type']
                assert 'USING gin (tags)' in indexes['ix_telemetry_events_tags']
                assert len(indexes) == 4
                constraints = (await observer.execute(text(
                    "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid='telemetry_events'::regclass"))).all()
                assert any(name == 'ck_telemetry_events_level' and 'warn' in definition for name, definition in constraints)
            assert isinstance(engine.pool, AsyncAdaptedQueuePool)
            async with factory() as session:
                with pytest.raises(SQLAlchemyError):
                    async with session.begin():
                        await session.execute(text("INSERT INTO telemetry_events(timestamp,service,event_type,level) VALUES(now(),'backoffice','navigation_viewed','fatal')"))
            assert engine.pool.checkedout() == 0
        finally:
            await engine.dispose()
    asyncio.run(run())


@pytest.mark.parametrize('valid_count,invalid_count', [(5, 0), (3, 2), (0, 4)])
def test_http_actual_rows_partial_validation_and_single_bulk(monkeypatch, valid_count, invalid_count):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        statements = []
        def observe(conn, cursor, statement, parameters, context, executemany):
            if statement.startswith('INSERT INTO telemetry_events'):
                statements.append(statement)
        sql_event.listen(engine.sync_engine, 'before_cursor_execute', observe)
        try:
            async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
                headers = {'Authorization': 'Bearer ' + create_access_token(uuid4(), 'technology')}
                ctx = (await client.post('/telemetry/context', json={'clinicId': None}, headers=headers)).json()
                raw = [event(ctx) for _ in range(valid_count)]
                for value in raw: value['eventId'] = str(uuid4())
                raw += [None] * invalid_count
                headers['X-Telemetry-Context'] = ctx['contextToken']
                response = await client.post('/telemetry/events', json={'events': raw}, headers=headers)
                assert response.status_code == 200 and response.json() == {'received': valid_count + invalid_count, 'stored': valid_count, 'rejected': invalid_count}
                assert len(statements) == (1 if valid_count else 0)
                if valid_count > 1: assert '), (' in statements[0]
                rows = await rows_for(factory, [v['eventId'] for v in raw if isinstance(v, dict)])
                assert len(rows) == valid_count
                assert all(row.id.version == 4 and row.tags['jurisdiction'] is None for row in rows)
                assert all('userId' not in row.tags and 'sessionId' not in row.tags for row in rows)
            assert engine.pool.checkedout() == 0
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_real_internal_counts_decimal_mapping_and_duplicate_policy(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            raw = example('frontend_timing_measured')
            raw['properties'].update(metric='cls', value=0.125)
            batch = validate_events([raw, None, raw])
            result = await storage.store_batch(batch)
            assert result == StorageResult(3, 2, 1)
            rows = await rows_for(factory, [raw['eventId']])
            assert len(rows) == 1
            assert all(row.value == Decimal('0.125') and row.message is None and row.level == 'info' for row in rows)
            assert all(row.timestamp.isoformat().startswith('2026-12-09T10:30:00') for row in rows)
            assert all(row.tags['metric'] == 'cls' and 'value' not in row.tags and 'requestId' not in row.tags for row in rows)
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_real_postgresql_error_rolls_back_entire_http_batch(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        real_insert = storage.persist_idempotent
        async def failing_insert(session, rows, received_at):
            await real_insert(session, rows, received_at)
            await session.execute(text('SELECT 1 / 0'))
        monkeypatch.setattr(storage, 'persist_idempotent', failing_insert)
        try:
            async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
                headers = {'Authorization': 'Bearer ' + create_access_token(uuid4(), 'technology')}
                ctx = (await client.post('/telemetry/context', json={'clinicId': None}, headers=headers)).json()
                raw = [event(ctx) for _ in range(3)]
                for value in raw: value['eventId'] = str(uuid4())
                headers['X-Telemetry-Context'] = ctx['contextToken']
                response = await client.post('/telemetry/events', json={'events': raw}, headers=headers)
                assert response.status_code == 503 and response.json() == {'detail': 'Telemetry storage unavailable'}
                assert await rows_for(factory, [v['eventId'] for v in raw]) == []
            assert engine.pool.checkedout() == 0
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_real_envelope_security_and_unknown_properties_do_not_insert(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        try:
            async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
                headers = {'Authorization': 'Bearer ' + create_access_token(uuid4(), 'technology')}
                ctx = (await client.post('/telemetry/context', json={'clinicId': None}, headers=headers)).json()
                headers['X-Telemetry-Context'] = ctx['contextToken']
                for payload in [{}, {'events': None}, {'events': [None] * 21}]:
                    assert (await client.post('/telemetry/events', json=payload, headers=headers)).status_code == 422
                empty = await client.post('/telemetry/events', json={'events': []}, headers=headers)
                assert empty.status_code == 200 and empty.json() == {'received': 0, 'stored': 0, 'rejected': 0}
                raw = event(ctx); raw['eventId'] = str(uuid4())
                secret = copy.deepcopy(raw); secret['properties']['password'] = 'synthetic-private-marker'
                response = await client.post('/telemetry/events', json={'events': [secret]}, headers=headers)
                assert response.status_code == 200 and response.json() == {'received': 1, 'stored': 0, 'rejected': 1}
                assert await rows_for(factory, [raw['eventId']]) == []
                wrong = copy.deepcopy(raw); wrong['userId'] = 'ps_' + 'a' * 64
                assert (await client.post('/telemetry/events', json={'events': [raw, wrong]}, headers=headers)).status_code == 403
                assert await rows_for(factory, [raw['eventId']]) == []
                assert (await client.post('/telemetry/events', json={'events': [raw]})).status_code == 401
                forbidden = example('inbound_order_completed')
                assert (await client.post('/telemetry/events', json={'events': [forbidden]}, headers=headers)).status_code == 403
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_insert_only_database_role_can_store_without_update_delete(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        role = 'telemetry_test_writer_' + uuid4().hex
        try:
            async with engine.begin() as conn:
                await conn.execute(text(f'CREATE ROLE {role} NOLOGIN'))
                await conn.execute(text(f'GRANT USAGE ON SCHEMA public TO {role}'))
                await conn.execute(text(f'GRANT INSERT ON telemetry_events TO {role}'))
                permissions = (await conn.execute(text(
                    "SELECT has_table_privilege(:role,'telemetry_events','INSERT'), "
                    "has_table_privilege(:role,'telemetry_events','UPDATE'), "
                    "has_table_privilege(:role,'telemetry_events','DELETE'), "
                    "has_table_privilege(:role,'telemetry_events','TRUNCATE')"), {'role': role})).one()
                assert permissions == (True, False, False, False)
            raw = example()
            from app.telemetry.mapping import map_event
            from app.telemetry.repository import insert_rows
            async with factory() as session, session.begin():
                await session.execute(text(f'SET LOCAL ROLE {role}'))
                await insert_rows(session, [map_event(validate_events([raw]).events[0])])
            assert len(await rows_for(factory, [raw['eventId']])) == 1
            for statement in ['UPDATE telemetry_events SET message=NULL WHERE false', 'DELETE FROM telemetry_events WHERE false']:
                async with factory() as session:
                    with pytest.raises(SQLAlchemyError):
                        async with session.begin():
                            await session.execute(text(f'SET LOCAL ROLE {role}'))
                            await session.execute(text(statement))
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_inventory_commits_and_existing_sinks_persist_in_out_and_technical_event(monkeypatch):
    async def run():
        engine, factory, config = connection(monkeypatch)
        from app.db.session import get_session
        from app.inventory.models import InventoryMovement
        from app.reference_data import seed
        service = incident_producer.IncidentProducer(config)
        monkeypatch.setattr(incident_producer, '_producer', service)
        async def override_session():
            async with factory() as session: yield session
        app.dependency_overrides[get_session] = override_session
        try:
            async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
                actor = uuid4()
                admin = {'Authorization': 'Bearer ' + create_access_token(actor, 'inventoryAdmin')}
                manager = {'Authorization': 'Bearer ' + create_access_token(actor, 'inventoryManager', clinic_ids=(seed.US_CLINIC,))}
                response = await client.post('/inventory/items', json={'title': 'Synthetic storage gauze', 'product_code': 'SYN-STO-' + uuid4().hex, 'unit': 'piece'}, headers=admin)
                assert response.status_code == 201
                item = response.json()['id']
                response = await client.post(f'/inventory/items/{item}/clinics/{seed.US_CLINIC}/configuration', json={'reorder_point': 2}, headers=manager)
                assert response.status_code in (200, 201)
                movements = []
                for kind, quantity in [('in', 5), ('out', 1)]:
                    response = await client.post('/inventory/movements', json={'item_id': item, 'clinic_id': str(seed.US_CLINIC), 'kind': kind, 'quantity': quantity}, headers=manager)
                    assert response.status_code == 201
                    movements.append(response.json()['id'])
                    await asyncio.gather(*service.tasks)
                while service.queue.pending: await service.queue.flush()
                assert service.queue.counts['discarded'] == 0
                async with factory() as session:
                    for identity in movements:
                        assert await session.get(InventoryMovement, UUID(identity)) is not None
                    persisted = list((await session.scalars(select(TelemetryRecord).where(
                        TelemetryRecord.event_type.in_(['inbound_order_completed', 'outbound_order_completed'])))).all())
                    assert {'inbound_order_completed', 'outbound_order_completed'} <= {r.event_type for r in persisted}
                headers = {'Authorization': 'Bearer ' + create_access_token(uuid4(), 'technology')}
                ctx = (await client.post('/telemetry/context', json={'clinicId': None}, headers=headers)).json()
                raw = event(ctx); raw['eventId'] = str(uuid4())
                headers['X-Telemetry-Context'] = ctx['contextToken']
                assert (await client.post('/telemetry/events', json={'events': [raw]}, headers=headers)).status_code == 200
                assert len(await rows_for(factory, [raw['eventId']])) == 1
        finally:
            app.dependency_overrides.pop(get_session, None)
            await service.close()
            await engine.dispose()
    asyncio.run(run())
