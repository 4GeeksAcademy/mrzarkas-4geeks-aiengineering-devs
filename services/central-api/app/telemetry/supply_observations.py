"""Durable authorized attempts and bounded regional expiry observations; no stock writes."""
import asyncio
import json
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import case, exists, func, literal, select, tuple_
from sqlalchemy.dialects.postgresql import UUID as PGUUID, insert
from sqlalchemy.orm import aliased, load_only

from app.db import session as database
from app.inventory.models import InventoryItem, InventoryLot, InventoryMovement
from app.inventory.policies import allow, scope
from app.reference_data.models import Clinic, Jurisdiction
from app.telemetry.identity import keys, region_settings
from app.telemetry.models import SupplyExpiryScan, SupplyOutbox, TelemetryIngestion, TelemetryRecord
from app.telemetry.supply_facts import fact_event
from app.telemetry.supply_outbox import enabled, put_event
from app.telemetry.supply_schemas import SUPPLY_MODELS


async def authorized(session, actor, item_id, clinic_id, permission):
    allow(actor, permission)
    item = await session.get(InventoryItem, item_id)
    clinic = await session.get(Clinic, clinic_id)
    if item is None or not item.is_active or clinic is None:
        return None
    scope(actor, clinic)
    country = await session.get(Jurisdiction, clinic.jurisdiction_id)
    if country is None or not country.is_active or country.key not in {'US', 'UK'}:
        return None
    return item, clinic, country


async def record_rejected(settings, actor, item_id, clinic_id, kind, identity, at):
    if not enabled(settings) or kind not in {'in', 'out', 'adjust', 'configuration'}:
        return False
    try:
        if database.SessionLocal is None:
            raise RuntimeError('Observation storage unavailable')
        async with database.SessionLocal() as session, session.begin():
            try:
                source = await authorized(session, actor, item_id, clinic_id,
                    'config:write' if kind == 'configuration' else 'adjust:write' if kind == 'adjust' else 'movement:write')
            except HTTPException:
                return False  # Preserve the validation response; never fabricate an authorized fact.
            if source is None:
                return False
            item, clinic, country = source
            if not enabled(settings, country.key):
                return False
            keys(region_settings(settings, country.key))
            event = fact_event('direct_stock_edit_rejected', identity, at,
                dict(jurisdiction=country.key, country=country.key, environment=settings.app_environment,
                    clinic_id=clinic.id, product_id=item.id, product_category=item.product_category,
                    quantity=0, unit=item.unit))
            await put_event(session, event)
        return True
    except asyncio.CancelledError:
        raise
    except Exception:
        raise HTTPException(503, 'Supply observation capture unavailable') from None


def expiry_query(country, at, *, item_id=None, clinic_id=None, cursor=None, limit=100):
    # Reconstruct quantity only from accepted movements. A mixed/unknown historic
    # country anywhere in the item/clinic invalidates a regional expiry assertion.
    foreign = aliased(InventoryMovement)
    invalid = exists(select(foreign.id).where(foreign.item_id == InventoryItem.id,
        foreign.clinic_id == Clinic.id, (foreign.jurisdiction_key.is_(None)) |
        (foreign.jurisdiction_key != country) | (foreign.jurisdiction_id.is_(None)) |
        (foreign.jurisdiction_id != Clinic.jurisdiction_id))).correlate(InventoryItem, Clinic)
    expiry = case((InventoryItem.uses_lots, func.coalesce(InventoryLot.expiry_date, InventoryItem.expiry_date)),
                  else_=InventoryItem.expiry_date)
    lot_key = func.coalesce(InventoryLot.id, literal(UUID(int=0), type_=PGUUID(as_uuid=True)))
    amount = func.sum(InventoryMovement.delta)
    query = select(InventoryItem.id, Clinic.id, InventoryLot.id, InventoryItem.product_category,
        InventoryItem.unit, expiry.label('expiry'), amount.label('quantity')).select_from(InventoryMovement)
    query = query.join(InventoryItem, InventoryItem.id == InventoryMovement.item_id).join(Clinic,
        Clinic.id == InventoryMovement.clinic_id).join(Jurisdiction, Jurisdiction.id == Clinic.jurisdiction_id)
    query = query.outerjoin(InventoryLot, (InventoryLot.id == InventoryMovement.lot_id) &
        (InventoryLot.item_id == InventoryItem.id))
    query = query.where(InventoryItem.is_active, Clinic.is_active, Jurisdiction.is_active,
        Jurisdiction.key == country, InventoryMovement.result == 'accepted', ~invalid,
        (~InventoryItem.uses_lots) | InventoryLot.id.is_not(None),
        expiry >= at.date(), expiry <= at.date()+timedelta(days=30)).group_by(
        InventoryItem.id, Clinic.id, InventoryLot.id).having(amount > 0)
    if item_id is not None:
        query = query.where(InventoryItem.id == item_id)
    if clinic_id is not None:
        query = query.where(Clinic.id == clinic_id)
    if cursor is not None:
        query = query.where(tuple_(Clinic.id, InventoryItem.id, lot_key) > tuple(UUID(value) for value in cursor))
    return query.order_by(Clinic.id, InventoryItem.id, lot_key).limit(limit)


async def observe_expiry(session, settings, country, *, item_id=None, clinic_id=None, cursor=None, at=None):
    at = at or datetime.now(UTC)
    rows = (await session.execute(expiry_query(country, at, item_id=item_id, clinic_id=clinic_id, cursor=cursor))).all()
    for item, clinic, lot, category, unit, expiry, amount in rows:
        fact = f'{country}|{clinic}|{item}|{lot if lot else "product"}|{at:%Y-%m}'
        event = fact_event('supply_expiry_flagged', fact, at, dict(jurisdiction=country, country=country,
            environment=settings.app_environment, clinic_id=clinic, product_id=item, product_category=category,
            quantity=int(amount), unit=unit, lot_id=lot, expiry_date=expiry))
        if await session.get(SupplyOutbox, event.eventId) is not None:
            continue
        historic = await session.scalar(select(TelemetryRecord).join(TelemetryIngestion,
            TelemetryIngestion.record_id == TelemetryRecord.id).where(TelemetryIngestion.event_id == event.eventId))
        if historic is not None:
            # Adopt the real first monthly observation, never overwrite its time/quantity.
            props = {key:value for key,value in historic.tags.items() if key not in {'eventId','schemaVersion'}}
            event = SUPPLY_MODELS['supply_expiry_flagged'].model_validate_json(json.dumps(dict(
                eventId=str(event.eventId), timestamp=historic.timestamp.isoformat(),
                event_type='supply_expiry_flagged', properties=props)))
            previous=event.properties
            if (previous.country!=country or previous.jurisdiction!=country or previous.environment!=settings.app_environment
                    or previous.clinic_id!=clinic or previous.product_id!=item or previous.lot_id!=lot
                    or event.timestamp.astimezone(UTC).strftime('%Y-%m')!=at.strftime('%Y-%m')
                    or previous.quantity<=0 or previous.expiry_date is None
                    or not 0 <= (previous.expiry_date-event.timestamp.astimezone(UTC).date()).days <= 30):
                raise ValueError('Historic expiry observation scope unavailable')
        await put_event(session, event)
    return rows


async def record_expiry(settings, actor, item_id, clinic_id):
    if not enabled(settings):
        return False
    try:
        async with database.SessionLocal() as session, session.begin():
            source = await authorized(session, actor, item_id, clinic_id, 'stock:read')
            if source is None or not enabled(settings, source[2].key):
                return False
            keys(region_settings(settings, source[2].key))
            await observe_expiry(session, settings, source[2].key, item_id=item_id, clinic_id=clinic_id)
        return True
    except asyncio.CancelledError:
        raise
    except Exception:
        raise HTTPException(503, 'Supply observation capture unavailable') from None


async def record_catalog_expiry(session, settings, item_id):
    if not enabled(settings):
        return
    try:
        countries=(settings.telemetry_processing_region,) if settings.telemetry_processing_region else ('US','UK')
        for country in countries:
            keys(region_settings(settings, country))
            cursor=None
            while True:
                rows=await observe_expiry(session,settings,country,item_id=item_id,cursor=cursor)
                if len(rows)<100:
                    break
                item,clinic,lot=rows[-1][:3]
                cursor=[str(clinic),str(item),str(lot or UUID(int=0))]
    except asyncio.CancelledError:
        raise
    except Exception:
        raise HTTPException(503,'Supply observation capture unavailable') from None


async def scan_region(settings, country, *, at=None):
    if not enabled(settings, country) or database.SessionLocal is None:
        return 0
    keys(region_settings(settings, country))
    at = at or datetime.now(UTC)
    async with database.SessionLocal() as session, session.begin():
        await session.execute(insert(SupplyExpiryScan).values(environment=settings.app_environment,
            country=country, scan_day=at.date(), next_scan_at=at).on_conflict_do_nothing())
        state = await session.scalar(select(SupplyExpiryScan).where(
            SupplyExpiryScan.environment == settings.app_environment, SupplyExpiryScan.country == country)
            .with_for_update(skip_locked=True))
        if state is None or state.next_scan_at > at and state.scan_day == at.date():
            return 0
        if state.scan_day != at.date():
            state.cursor = None
            state.scan_day = at.date()
        rows = await observe_expiry(session, settings, country, cursor=state.cursor, at=at)
        if len(rows) == 100:
            item, clinic, lot = rows[-1][:3]
            state.cursor = [str(clinic), str(item), str(lot or UUID(int=0))]
            state.next_scan_at = at
        else:
            state.cursor = None
            state.last_complete_at = at
            state.next_scan_at = at + timedelta(seconds=60)
        return len(rows)
