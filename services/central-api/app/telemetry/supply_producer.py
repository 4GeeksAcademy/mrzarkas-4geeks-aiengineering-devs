"""Canonical supply facts from authorized domain sources, never browser assertions."""
import asyncio
from datetime import UTC, datetime
from uuid import NAMESPACE_URL, UUID, uuid5

from sqlalchemy import select

from app.db import session as database
from app.inventory.models import InventoryItem, InventoryLot, InventoryMovement
from app.inventory.policies import allow, scope
from app.inventory.service import quantity
from app.inventory.threshold_models import InventoryThresholdTransition
from app.reference_data.models import Clinic, Jurisdiction
from app.telemetry.identity import region_settings, keys
from app.telemetry.models import TelemetryIngestion
from app.telemetry.storage import store_batch
from app.telemetry.storage_schemas import ValidatedBatch
from app.telemetry.supply_schemas import supply_event
from app.telemetry.supply_facts import movement_event, threshold_event


async def context(session, actor, clinic_id, settings):
    clinic = await session.get(Clinic, clinic_id)
    if clinic is None:
        raise ValueError('Supply clinic unavailable')
    scope(actor, clinic)
    country = await session.get(Jurisdiction, clinic.jurisdiction_id)
    if country is None or not country.is_active or country.key not in {'US', 'UK'}:
        raise ValueError('Supply jurisdiction unavailable')
    keys(region_settings(settings, country.key))
    return country


def common(settings, country, item, clinic_id, amount, unit, lot_id=None, expiry_date=None):
    return dict(jurisdiction=country, environment=settings.app_environment, clinic_id=clinic_id,
                country=country, product_id=item.id, product_category=item.product_category,
                quantity=amount, unit=unit, lot_id=lot_id, expiry_date=expiry_date)


async def emit(session, settings, name, fact, at, properties, *, flag_once=False):
    identity = uuid5(NAMESPACE_URL, f'healthcore|supply1.4|{settings.app_environment}|{name}|{fact}')
    # Repeated observations of the same monthly flag are not new facts. Preserve
    # the first observation rather than overwriting its quantity or timestamp.
    if flag_once and await session.get(TelemetryIngestion, identity) is not None:
        return
    event = supply_event(identity, at, name, properties)
    result = await store_batch(ValidatedBatch(1, (event,)))
    if result.rejected:
        if flag_once and await session.get(TelemetryIngestion, identity) is not None:
            return
        raise ValueError('Supply event content conflict')


async def movement(settings, actor, movement_id):
    async with database.SessionLocal() as session:
        value = await session.get(InventoryMovement, movement_id)
        if value is None or value.actor_id != actor.id or value.kind not in {'in', 'out'} or value.result != 'accepted':
            raise ValueError('Supply movement unavailable')
        allow(actor, 'movement:write')
        country = await context(session, actor, value.clinic_id, settings)
        if value.jurisdiction_key != country.key or value.jurisdiction_id != country.id:
            raise ValueError('Supply historical jurisdiction mismatch')
        event = movement_event(value, settings.app_environment)
        result = await store_batch(ValidatedBatch(1, (event,)))
        if result.rejected:
            raise ValueError('Supply event content conflict')


async def threshold(settings, actor, transition_id):
    async with database.SessionLocal() as session:
        transition = await session.get(InventoryThresholdTransition, transition_id)
        if transition is None or transition.kind != 'activated' or transition.stock_quantity is None:
            return
        value = await session.get(InventoryMovement, transition.movement_id)
        if value is None or value.actor_id != actor.id or value.result != 'accepted':
            raise ValueError('Supply crossing unavailable')
        allow(actor, 'adjust:write' if value.kind in {'adjust', 'correction'} else 'movement:write')
        country = await context(session, actor, value.clinic_id, settings)
        if (value.jurisdiction_key != country.key or transition.jurisdiction_key != country.key
                or value.jurisdiction_id != country.id or transition.jurisdiction_id != country.id):
            raise ValueError('Supply crossing jurisdiction mismatch')
        event = threshold_event(value, transition, settings.app_environment)
        result = await store_batch(ValidatedBatch(1, (event,)))
        if result.rejected:
            raise ValueError('Supply event content conflict')


async def expiry(settings, actor, item_id, clinic_id):
    from app.telemetry.supply_observations import record_expiry
    from app.telemetry.supply_outbox import kick
    await record_expiry(settings, actor, item_id, clinic_id)
    kick()


async def rejected(settings, actor, item_id, clinic_id, kind, operation_id, at):
    from app.telemetry.supply_observations import record_rejected
    from app.telemetry.supply_outbox import kick
    await record_rejected(settings,actor,item_id,clinic_id,kind,operation_id,at)
    kick()


def capture(kind, actor, *identities):
    """Use the existing optional producer lifecycle and quotas; never fail business."""
    try:
        from app.telemetry import incident_producer
        service = incident_producer._producer
        if kind not in {'movement', 'threshold', 'expiry', 'rejected'}:
            return False
        if (service is None or service.closed or service.settings.app_environment not in {'development', 'test'}
                or database.SessionLocal is None or len(service.supply_tasks) >= 16):
            return False
        prior = tuple(service.tasks)
        async def prepare():
            try:
                # Existing legacy producers have100ms source deadlines. Finish
                # their already-admitted work before adding canonical DB reads.
                async with service.supply_gate:
                    pending = tuple(set(prior) | set(service.tasks))
                    if pending:
                        await asyncio.gather(*pending, return_exceptions=True)
                    if service.closed:
                        return
                    await asyncio.wait_for(globals()[kind](service.settings, actor, *identities), timeout=2)
            except asyncio.CancelledError:
                service.discarded += 1
                raise
            except Exception:
                service.discarded += 1
        task = asyncio.create_task(prepare())
        service.supply_tasks.add(task)
        task.add_done_callback(service.supply_tasks.discard)
        return True
    except Exception:
        return False
