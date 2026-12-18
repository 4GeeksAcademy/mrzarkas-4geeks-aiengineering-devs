"""Canonical supply events from real domain HTTP and immutable PostgreSQL sources."""
import asyncio
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from app.auth.security import create_access_token
from app.db.session import get_session
from app.main import app
from app.telemetry import incident_producer, supply_producer
from app.telemetry.models import TelemetryRecord
from app.inventory.models import InventoryMovement
from app.reference_data import seed
from test_telemetry_storage_integration import connection

pytestmark = pytest.mark.integration


def test_purchase_arithmetic_is_exact_at_accepted_limits():
    from app.inventory.service import purchase_total
    assert purchase_total(Decimal('999999999999.999999'), 10**18) == Decimal('999999999999999999000000000000.000000')
    assert purchase_total(None, 10**18) is None


@pytest.mark.parametrize('region', ['US', 'UK'])
def test_canonical_business_path_cost_snapshots_and_durable_replay(monkeypatch, region):
    async def run():
        engine, factory, settings = connection(monkeypatch)
        service = incident_producer.IncidentProducer(settings)
        monkeypatch.setattr(incident_producer, '_producer', service)
        async def sessions():
            async with factory() as session:
                yield session
        app.dependency_overrides[get_session] = sessions
        clinic = seed.US_CLINIC if region == 'US' else seed.UK_CLINIC
        currency = 'USD' if region == 'US' else 'GBP'
        actor = uuid4()
        from app.auth.dependencies import Actor
        owner = Actor(actor, 'inventoryManager', clinic_ids=(clinic,))
        started = datetime.now(UTC)
        from app.telemetry.source_coverage import source_coverage
        async def coverage():
            async with factory() as session:
                return await source_coverage(session, started, datetime.now(UTC), environment='test', country=region)
        async def drain():
            if service.tasks:
                await asyncio.gather(*tuple(service.tasks))
            if service.supply_tasks:
                await asyncio.gather(*tuple(service.supply_tasks))
            while service.queue.pending:
                await service.queue.flush()
        try:
            async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
                catalog = {'Authorization': 'Bearer ' + create_access_token(actor, 'inventoryAdmin')}
                manager = {'Authorization': 'Bearer ' + create_access_token(actor, 'inventoryManager', clinic_ids=(clinic,))}
                expires = (datetime.now(UTC).date() + timedelta(days=10)).isoformat()
                response = await client.post('/inventory/items', json={'title': 'Synthetic canonical PPE',
                    'product_code': 'SYN-CAN-' + uuid4().hex, 'unit': 'piece', 'uses_lots': True,
                    'pack_label': 'box', 'pack_size': 5, 'product_category': 'ppe', 'expiry_date': expires}, headers=catalog)
                assert response.status_code == 201
                item = response.json()['id']
                lot = (await client.post(f'/inventory/items/{item}/lots', json={'code': 'SYN-' + uuid4().hex}, headers=catalog)).json()['id']
                assert (await client.post(f'/inventory/items/{item}/clinics/{clinic}/configuration', json={'reorder_point': 3}, headers=manager)).status_code == 200
                vendor = str(uuid4())
                body = {'item_id': item, 'clinic_id': str(clinic), 'lot_id': lot, 'kind': 'in',
                        'quantity': 2, 'unit': 'pack', 'unit_cost': '2.125', 'currency': currency, 'vendor_id': vendor}
                inbound = await client.post('/inventory/movements', json=body, headers=manager)
                assert inbound.status_code == 201
                assert Decimal(inbound.json()['total_cost']) == Decimal('21.25')
                await drain()
                body = {'item_id': item, 'clinic_id': str(clinic), 'lot_id': lot, 'kind': 'out',
                        'quantity': 9, 'department': 'chronic_care'}
                outbound = await client.post('/inventory/movements', json=body, headers=manager)
                assert outbound.status_code == 201
                await drain()
                assert (await client.get(f'/inventory/items/{item}/stock', params={'clinic_id': str(clinic), 'lot_id': lot}, headers=manager)).json()['quantity'] == 1
                await drain()
                denied = await client.post('/inventory/movements', json=dict(body, kind='in', department=None, stock=999), headers=manager)
                assert denied.status_code == 422
                await drain()
                async with factory() as session:
                    records = list((await session.scalars(select(TelemetryRecord).where(TelemetryRecord.tags.contains({'product_id': item})))).all())
                events = {record.event_type: record for record in records}
                assert set(events) == {'inbound_order_created', 'outbound_order_created', 'stock_threshold_triggered',
                                       'direct_stock_edit_rejected', 'supply_expiry_flagged'}
                assert len(records) == 5
                assert all(row.tags['country'] == region and row.tags['clinic_id'] == str(clinic) for row in records)
                assert all(row.tags['schemaVersion'] == '1.4.0' and row.tags['product_category'] == 'ppe' for row in records)
                entry = events['inbound_order_created']
                ctx = (await client.post('/telemetry/context', json={'clinicId': None}, headers=manager)).json()
                forged = dict(eventId=str(uuid4()), timestamp=datetime.now(UTC).isoformat(), sessionId=ctx['sessionId'],
                    userId=ctx['userId'], schemaVersion='1.4.0', requestId=None, event_type='inbound_order_created',
                    properties={key: value for key, value in entry.tags.items() if key not in {'eventId', 'schemaVersion'}})
                public = await client.post('/telemetry/events', json={'events': [forged]},
                    headers=dict(manager, **{'X-Telemetry-Context': ctx['contextToken']}))
                assert public.status_code == 200 and public.json() == {'received': 1, 'stored': 0, 'rejected': 1}
                assert Decimal(entry.tags['total_cost']) == Decimal('21.25') and entry.tags['quantity'] == 10
                assert entry.tags['unit'] == 'piece' and entry.tags['vendor_id'] == vendor
                assert events['outbound_order_created'].tags['department'] == 'chronic_care'
                assert events['stock_threshold_triggered'].tags['quantity'] == 1
                assert events['supply_expiry_flagged'].tags['lot_id'] == lot
                assert events['supply_expiry_flagged'].tags['quantity'] == 10  # first monthly observation
                assert events['direct_stock_edit_rejected'].tags['quantity'] == 0
                assert all(not {'userId', 'sessionId', 'reason', 'title'} & row.tags.keys() for row in records)
                measured = await coverage()
                assert measured['completeness'] == 'UNPROVEN'
                assert measured['unmeasurable_sources'] == ['direct_stock_edit_rejected', 'supply_expiry_flagged']
                assert all(value['status'] == 'RECONCILED_IN_WINDOW' for value in measured['sources'].values())
                assert [value['expected'] for value in measured['sources'].values()] == [1, 1, 1]
                changed = await client.patch(f'/inventory/items/{item}', json={'product_category': 'equipment',
                    'expiry_date': (datetime.now(UTC).date() + timedelta(days=60)).isoformat()}, headers=catalog)
                assert changed.status_code == 200
                supply_producer.capture('movement', owner, __import__('uuid').UUID(inbound.json()['id']))
                await drain()
                async with factory() as session:
                    original = await session.get(InventoryMovement, __import__('uuid').UUID(inbound.json()['id']))
                    assert original.product_category == 'ppe' and original.total_cost == Decimal('21.25')
                    same = await session.get(TelemetryRecord, entry.id)
                    assert same.tags == entry.tags
                    assert len((await session.scalars(select(TelemetryRecord).where(TelemetryRecord.tags.contains({'product_id': item})))).all()) == 5
                invalid = dict(body, kind='in', department=None, quantity=1, unit_cost='1.00', currency='GBP' if currency == 'USD' else 'USD')
                assert (await client.post('/inventory/movements', json=invalid, headers=manager)).status_code == 422
                outside = {'Authorization': 'Bearer ' + create_access_token(uuid4(), 'inventoryManager', clinic_ids=())}
                assert (await client.get(f'/inventory/items/{item}/stock', params={'clinic_id': str(clinic)}, headers=outside)).status_code == 403
                async with factory() as session:
                    assert len((await session.scalars(select(InventoryMovement).where(InventoryMovement.item_id == __import__('uuid').UUID(item)))).all()) == 2
                # A committed business fact with capture disabled must be detected,
                # then a real replay closes this gap without changing stock again.
                with monkeypatch.context() as muted:
                    from app.inventory import router as inventory_router
                    muted.setattr(inventory_router, 'capture_supply', lambda *args: False)
                    from app.telemetry import supply_outbox
                    muted.setattr(supply_outbox, 'kick', lambda: False)
                    lost = await client.post('/inventory/movements', json=dict(body, kind='in', quantity=1,
                        department=None, unit_cost='1.00', currency=currency), headers=manager)
                assert lost.status_code == 201
                await drain()
                measured = await coverage()
                assert measured['sources']['inbound_order_created']['missing'] == 1
                assert measured['sources']['inbound_order_created']['status'] == 'GAPS'
                await supply_producer.movement(settings, owner, __import__('uuid').UUID(lost.json()['id']))
                assert (await coverage())['sources']['inbound_order_created']['status'] == 'RECONCILED_IN_WINDOW'
                # Detect duplicate/conflicting captures and unknown receipt without
                # deleting or repairing any source or telemetry record.
                async with factory() as session, session.begin():
                    tags = dict(entry.tags, eventId=str(uuid4()), quantity=999)
                    session.add(TelemetryRecord(timestamp=entry.timestamp, service='api',
                        event_type=entry.event_type, level='info', tags=tags))
                measured = await coverage()
                count = measured['sources']['inbound_order_created']
                assert count['duplicates'] == count['mismatched'] == count['missing_receipt'] == 1
                assert measured['sources']['outbound_order_created']['duplicates'] == 0
                legacy = await client.post('/inventory/movements', json=dict(body, quantity=1, department=None), headers=manager)
                assert legacy.status_code == 201
                await drain()
                count = (await coverage())['sources']['outbound_order_created']
                assert count['missing'] == 0 and count['incomplete_source'] == 1
                assert count['status'] == 'GAPS'
        finally:
            app.dependency_overrides.pop(get_session, None)
            await service.close()
            await engine.dispose()
    asyncio.run(run())


def test_source_coverage_refuses_unapproved_or_invalid_scope():
    from app.telemetry.source_coverage import source_coverage
    async def run():
        at = datetime.now(UTC)
        for environment, country, start, end in [
            ('production', 'US', at, at + timedelta(days=1)),
            ('test', 'FR', at, at + timedelta(days=1)),
            ('test', 'US', at.replace(tzinfo=None), at),
            ('test', 'US', at, at),
        ]:
            with pytest.raises(ValueError, match='Invalid synthetic'):
                await source_coverage(None, start, end, environment=environment, country=country)
    asyncio.run(run())


@pytest.mark.parametrize('days,expected', [(0, 1), (30, 1), (31, 0), (-1, 0)])
def test_expiry_window_lot_precedence_and_repeat_observation(monkeypatch, days, expected):
    async def run():
        engine, factory, settings = connection(monkeypatch)
        service = incident_producer.IncidentProducer(settings)
        monkeypatch.setattr(incident_producer, '_producer', service)
        async def sessions():
            async with factory() as session:
                yield session
        app.dependency_overrides[get_session] = sessions
        actor = uuid4()
        try:
            async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
                catalog = {'Authorization': 'Bearer ' + create_access_token(actor, 'inventoryAdmin')}
                manager = {'Authorization': 'Bearer ' + create_access_token(actor, 'inventoryManager', clinic_ids=(seed.US_CLINIC,))}
                item = (await client.post('/inventory/items', json={'title': 'Synthetic expiry', 'product_code': 'SYN-EXP-' + uuid4().hex,
                    'unit': 'piece', 'uses_lots': True, 'product_category': 'medication',
                    'expiry_date': (datetime.now(UTC).date() + timedelta(days=120)).isoformat()}, headers=catalog)).json()['id']
                lot = (await client.post(f'/inventory/items/{item}/lots', json={'code': 'SYN-' + uuid4().hex,
                    'expiry_date': (datetime.now(UTC).date() + timedelta(days=days)).isoformat()}, headers=catalog)).json()['id']
                await client.post(f'/inventory/items/{item}/clinics/{seed.US_CLINIC}/configuration', json={'reorder_point': 1}, headers=manager)
                assert (await client.post('/inventory/movements', json={'item_id': item, 'clinic_id': str(seed.US_CLINIC),
                    'lot_id': lot, 'kind': 'in', 'quantity': 2, 'unit_cost': '1.00', 'currency': 'USD'}, headers=manager)).status_code == 201
                await asyncio.gather(*tuple(service.tasks))
                await asyncio.gather(*tuple(service.supply_tasks))
                for _ in range(2):
                    assert (await client.get(f'/inventory/items/{item}/stock', params={'clinic_id': str(seed.US_CLINIC), 'lot_id': lot}, headers=manager)).status_code == 200
                    await asyncio.gather(*tuple(service.tasks))
                    await asyncio.gather(*tuple(service.supply_tasks))
                async with factory() as session:
                    records = (await session.scalars(select(TelemetryRecord).where(TelemetryRecord.event_type == 'supply_expiry_flagged',
                        TelemetryRecord.tags.contains({'product_id': item})))).all()
                    assert len(records) == expected
        finally:
            app.dependency_overrides.pop(get_session, None)
            await service.close()
            await engine.dispose()
    asyncio.run(run())
