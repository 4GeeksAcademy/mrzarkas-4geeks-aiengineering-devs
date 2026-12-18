"""Transactional domain capture and bounded durable publication inside the API."""
import asyncio
import json
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.db import session as database
from app.inventory.threshold_models import InventoryThresholdTransition
from app.reference_data.models import Clinic, Jurisdiction
from app.telemetry.identity import keys, region_settings
from app.telemetry.models import SupplyOutbox
from app.telemetry.storage import store_batch
from app.telemetry.storage_schemas import ValidatedBatch
from app.telemetry.supply_facts import movement_event, threshold_event
from app.telemetry.supply_schemas import SUPPLY_MODELS


def settings_now():
    # Same configuration source as existing optional producers and test fixtures.
    from app.telemetry.incident_producer import get_settings
    return get_settings()


def enabled(settings, country=None):
    return (settings.telemetry_enabled and settings.app_environment in {'development', 'test'}
        and (country is None or country in {'US', 'UK'} and
             settings.telemetry_processing_region in {None, country}))


async def put_event(session, event):
    at = datetime.now(UTC)
    await session.execute(insert(SupplyOutbox).values(event_id=event.eventId,
        environment=event.properties.environment, country=event.properties.country,
        event_type=event.event_type, payload=event.model_dump(mode='json'), created_at=at,
        next_attempt_at=at, attempts=0).on_conflict_do_nothing(index_elements=['event_id']))


async def enqueue(session, movement, transition_id, settings):
    if not enabled(settings, movement.jurisdiction_key):
        return
    try:
        country = await session.get(Jurisdiction, movement.jurisdiction_id)
        clinic = await session.get(Clinic, movement.clinic_id)
        if (country is None or not country.is_active or clinic is None or not clinic.is_active
                or country.key != movement.jurisdiction_key or clinic.jurisdiction_id != country.id):
            raise ValueError('Supply source region unavailable')
        keys(region_settings(settings, country.key))
        events = [movement_event(movement, settings.app_environment)] if movement.kind in {'in', 'out'} else []
        if transition_id is not None:
            transition = await session.get(InventoryThresholdTransition, transition_id)
            if (transition is None or transition.movement_id != movement.id
                    or transition.jurisdiction_id != country.id or transition.jurisdiction_key != country.key):
                raise ValueError('Supply crossing source unavailable')
            if transition.kind == 'activated':
                events.append(threshold_event(movement, transition, settings.app_environment))
        at = datetime.now(UTC)
        for event in events:
            session.add(SupplyOutbox(event_id=event.eventId, environment=settings.app_environment,
                country=country.key, event_type=event.event_type, payload=event.model_dump(mode='json'),
                created_at=at, next_attempt_at=at, attempts=0))
        await session.flush()
        from app.telemetry.supply_observations import observe_expiry
        await observe_expiry(session, settings, country.key, item_id=movement.item_id, clinic_id=movement.clinic_id)
    except asyncio.CancelledError:
        raise
    except Exception:
        # Caller owns the business transaction: do not turn this into a savepoint
        # or swallow failure and return a successful unrecorded movement.
        raise HTTPException(503, 'Supply capture unavailable') from None


async def publish_region(settings, country):
    if not enabled(settings, country) or database.SessionLocal is None:
        return 0
    keys(region_settings(settings, country))
    delivered = 0
    async with database.SessionLocal() as session, session.begin():
        at = datetime.now(UTC)
        rows = (await session.scalars(select(SupplyOutbox).where(
            SupplyOutbox.environment == settings.app_environment, SupplyOutbox.country == country,
            SupplyOutbox.delivered_at.is_(None), SupplyOutbox.next_attempt_at <= at)
            .order_by(SupplyOutbox.next_attempt_at, SupplyOutbox.created_at, SupplyOutbox.event_id)
            .limit(20).with_for_update(skip_locked=True))).all()
        # Per-event ACKs ensure one conflicting identity cannot hide good events.
        for row in rows:
            row.attempts += 1
            row.error_code = 'payload'
            try:
                event = SUPPLY_MODELS[row.event_type].model_validate_json(json.dumps(row.payload))
                if (event.eventId != row.event_id or event.properties.country != country
                        or event.properties.jurisdiction != country or event.properties.environment != settings.app_environment):
                    raise ValueError('Supply payload scope mismatch')
                row.error_code = 'storage'
                result = await store_batch(ValidatedBatch(1, (event,)))
                if result.stored == 1 and result.rejected == 0:
                    row.delivered_at = datetime.now(UTC)
                    row.error_code = None
                    delivered += 1
                else:
                    row.error_code = 'conflict'
            except asyncio.CancelledError:
                raise
            except Exception:
                pass  # Only fixed error codes are retained, never SQL or payload logs.
            if row.delivered_at is None:
                row.next_attempt_at = at + timedelta(seconds=min(2 ** min(row.attempts, 6), 60))
    return delivered


async def publish(settings):
    if not enabled(settings):
        return 0
    total = 0
    for country in (settings.telemetry_processing_region,) if settings.telemetry_processing_region else ('US', 'UK'):
        total += await publish_region(settings, country)
    return total


def kick():
    """Optional postcommit signal; pending records survive quota/timeout/restart."""
    from app.telemetry import incident_producer
    service = incident_producer._producer
    if service is None or service.closed or len(service.supply_tasks) >= 16:
        return False
    async def run():
        try:
            async with service.supply_gate:
                if service.tasks:
                    await asyncio.gather(*tuple(service.tasks), return_exceptions=True)
                await asyncio.wait_for(publish(service.settings), timeout=5)
        except asyncio.CancelledError:
            raise
        except Exception:
            service.discarded += 1
    task = asyncio.create_task(run())
    service.supply_tasks.add(task)
    task.add_done_callback(service.supply_tasks.discard)
    return True


def start(service):
    if service is None:
        # Resource-key requirements of legacy producers must not prevent recovery
        # of already committed outbox facts using the valid regional capture keys.
        service = SimpleNamespace(settings=settings_now().model_copy(deep=True), closed=False,
            supply_gate=asyncio.Semaphore(1), tasks=set(), discarded=0)
    if not enabled(service.settings):
        return None
    async def run():
        while not service.closed:
            await asyncio.sleep(1)
            try:
                async with service.supply_gate:
                    if service.tasks:
                        await asyncio.gather(*tuple(service.tasks), return_exceptions=True)
                    from app.telemetry.supply_observations import scan_region
                    for country in ((service.settings.telemetry_processing_region,) if
                            service.settings.telemetry_processing_region else ('US', 'UK')):
                        await asyncio.wait_for(scan_region(service.settings, country), timeout=5)
                    await asyncio.wait_for(publish(service.settings), timeout=5)
            except asyncio.CancelledError:
                raise
            except Exception:
                service.discarded += 1
    return asyncio.create_task(run())


async def stop(task):
    if task is not None:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
