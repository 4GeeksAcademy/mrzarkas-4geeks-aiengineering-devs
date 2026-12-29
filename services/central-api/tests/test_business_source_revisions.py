"""Owner-approved hash revisions, both partitions, and immutable source proof."""
import asyncio
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.inventory.models import InventoryMovement
from app.reference_data import seed
from app.reference_data.models import Clinic, Jurisdiction
from healthcore_business_performance.backfill import reprocess_months
from healthcore_business_performance.extraction import extract_business_events, load_snapshot
from app.reporting.source_revision_models import ApprovedSourceRevision, SourceReplacement
from healthcore_business_performance.source_revisions import replace_event, event_from_row
from healthcore_business_performance.publication import read_month
from healthcore_business_performance.transformation import transform_business_metrics
from app.telemetry.models import TelemetryRecord
from app.telemetry.source_closure import SyntheticClosureControl, digest, normalized
from app.telemetry.supply_facts import movement_event
from app.telemetry.supply_outbox import put_event
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_extraction_integration import params, source, deliver
from test_business_publication_integration import publish
from test_source_closure_integration import control


async def setup(factory, *, extra_clinic=False):
    february = datetime(2027, 2, 1, tzinfo=UTC)
    request = params('US', february)
    approved = request['control'].model_copy(update={'manual_backfill_digest': 'c'*64})
    destination = seed.US_CLINIC
    if extra_clinic:
        async with factory() as session, session.begin():
            jurisdiction = await session.scalar(select(Jurisdiction.id).where(Jurisdiction.key == 'US'))
            at, actor = datetime.now(UTC), uuid4()
            clinic = Clinic(key='synthetic-revision-'+uuid4().hex, label='Synthetic revision clinic',
                jurisdiction_id=jurisdiction, created_at=at, updated_at=at, created_by=actor, updated_by=actor)
            session.add(clinic)
            await session.flush()
            destination = clinic.id
        approved = approved.model_copy(update={'clinics': approved.clinics + (
            approved.clinics[0].model_copy(update={'clinic_id': destination, 'expected': (0,0,0,0)}),)})
    request['control'] = approved
    await source(factory, 'US', february)
    assert (await extract_business_events(factory, **request))['status'] == 'Extracted'
    await transform_business_metrics(factory, request['run_id'])
    await publish(factory, request)
    anchor = await load_snapshot(factory, request['run_id'])
    incoming = next(row for row in anchor['inputs'] if row['payload']['event_type'] == 'inbound_order_created')
    replacement = dict(unit_cost=Decimal('3'), total_cost=Decimal('30'))
    replacement.update(clinic_id=destination) if extra_clinic else replacement.update(timestamp=datetime(2027,3,10,tzinfo=UTC))
    revision = ApprovedSourceRevision(source_run_id=request['run_id'], semantic_key=incoming['semantic_key'],
        from_hash=incoming['content_hash'], evidence_digest='d'*64, replacement=SourceReplacement(**replacement))
    return request, incoming, revision, destination


def revision_controls(request, revisions, *, destination=None):
    approved = request['control']
    if destination is not None and destination != seed.US_CLINIC:
        return {date(2027,2,1): approved.model_copy(update={'revisions': revisions, 'clinics': tuple(
            row.model_copy(update={'projected_expected': (0,1,1,1) if row.clinic_id == seed.US_CLINIC else (1,0,0,0)})
            for row in approved.clinics)})}
    february = approved.model_copy(update={'revisions': revisions, 'clinics': (
        approved.clinics[0].model_copy(update={'projected_expected': (0,1,1,1)}),)})
    march = control('US', datetime(2027,3,1,tzinfo=UTC), (0,0,0,0)).model_copy(update={
        'instance_id': approved.instance_id, 'manual_backfill_digest': 'c'*64, 'revisions': revisions})
    march = march.model_copy(update={'clinics': (march.clinics[0].model_copy(update={'projected_expected': (1,0,0,0)}),)})
    return {date(2027,2,1): february, date(2027,3,1): march}


async def raw_source(factory):
    async with factory() as session:
        movements = (await session.execute(select(InventoryMovement.id, InventoryMovement.clinic_id,
            InventoryMovement.occurred_at, InventoryMovement.unit_cost, InventoryMovement.total_cost)
            .order_by(InventoryMovement.id))).all()
        captures = (await session.execute(select(TelemetryRecord.id, TelemetryRecord.timestamp, TelemetryRecord.tags)
            .order_by(TelemetryRecord.id))).all()
        return movements, captures


@pytest.mark.integration
@pytest.mark.parametrize('mode', ['month', 'clinic'])
def test_explicit_revision_recalculates_both_groups_and_preserves_source(monkeypatch, mode):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, incoming, revision, destination = await setup(factory, extra_clinic=mode=='clinic')
            before = await raw_source(factory)
            controls = revision_controls(request, (revision,), destination=destination if mode=='clinic' else None)
            args = dict(batch_id=uuid4(), environment='test', country='US', month_starts=tuple(controls),
                controls=controls, evaluated_at=datetime(2027,5,1,tzinfo=UTC))
            result = await reprocess_months(factory, **args)
            assert result['status'] == 'Completed', result
            assert await reprocess_months(factory, **args) == result
            assert await raw_source(factory) == before
            february = await read_month(factory, country='US', month_start=date(2027,2,1))
            original = next(row for row in february['rows'] if row['clinic_id'] == str(seed.US_CLINIC))
            assert Decimal(original['total_supply_cost']) == 0
            target_month = date(2027,2,1) if mode=='clinic' else date(2027,3,1)
            target = await read_month(factory, country='US', month_start=target_month)
            assert Decimal(next(row for row in target['rows'] if row['clinic_id']==str(destination))['total_supply_cost']) == 30
            accepted = replace_event(event_from_row(incoming), revision)
            successor = ApprovedSourceRevision(source_run_id=request['run_id'], semantic_key=incoming['semantic_key'],
                from_hash=digest(normalized(accepted)), evidence_digest='e'*64,
                replacement=SourceReplacement(unit_cost=Decimal('3.5'), total_cost=Decimal('35')))
            newer = revision_controls(request, (revision, successor), destination=destination if mode=='clinic' else None)
            revised = await reprocess_months(factory, **dict(args, batch_id=uuid4(), controls=newer))
            assert revised['status']=='Completed'
            after = await read_month(factory, country='US', month_start=target_month)
            assert Decimal(next(row for row in after['rows'] if row['clinic_id']==str(destination))['total_supply_cost']) == 35
            assert await raw_source(factory) == before
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


@pytest.mark.integration
@pytest.mark.parametrize('fault', ['hash','foreign_clinic','missing_month','incoherent_cost','stale_source'])
def test_invalid_revision_never_replaces_last_valid_publication(monkeypatch, fault):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, incoming, revision, destination = await setup(factory)
            previous = await read_month(factory, country='US', month_start=date(2027,2,1))
            if fault=='hash': revision=revision.model_copy(update={'from_hash':'0'*64})
            if fault=='foreign_clinic': revision=revision.model_copy(update={'replacement':revision.replacement.model_copy(update={'clinic_id':seed.UK_CLINIC})})
            if fault=='incoherent_cost': revision=revision.model_copy(update={'replacement':SourceReplacement(unit_cost=Decimal('3'),total_cost=Decimal('29'),timestamp=datetime(2027,3,10,tzinfo=UTC))})
            controls = revision_controls(request,(revision,))
            if fault=='missing_month': controls.pop(date(2027,3,1))
            if fault=='stale_source':
                async with factory() as session, session.begin():
                    original=await session.scalar(select(InventoryMovement).where(InventoryMovement.kind=='in'))
                    extra=InventoryMovement(item_id=original.item_id,clinic_id=original.clinic_id,lot_id=original.lot_id,
                        kind='in',delta=1,previous_quantity=1,unit=original.unit,pack_size=1,
                        jurisdiction_id=original.jurisdiction_id,jurisdiction_key='US',actor_id=uuid4(),
                        occurred_at=datetime(2027,2,15,tzinfo=UTC),product_category='ppe',
                        unit_cost=Decimal('1'),total_cost=Decimal('1'),currency='USD')
                    session.add(extra);await session.flush();event=movement_event(extra,'test');await put_event(session,event)
                await deliver(factory,[event])
            before=await raw_source(factory)
            result=await reprocess_months(factory,batch_id=uuid4(),environment='test',country='US',month_starts=tuple(controls),
                controls=controls,evaluated_at=datetime(2027,5,1,tzinfo=UTC))
            assert result['status']=='Incomplete'
            assert await read_month(factory,country='US',month_start=date(2027,2,1))==previous
            assert await read_month(factory,country='US',month_start=date(2027,3,1)) is None
            assert await raw_source(factory)==before
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


def test_plain_control_serialization_and_revision_validation_preserve_legacy_contract():
    approved=control('US',datetime(2027,2,1,tzinfo=UTC))
    payload=approved.model_dump(mode='json')
    assert 'revisions' not in payload and 'revision_policy' not in payload
    assert 'projected_expected' not in payload['clinics'][0]
    assert SyntheticClosureControl.model_validate_json(approved.model_dump_json()).model_dump(mode='json')==payload
    for data in [{'unit_cost':0.25},{'unit_cost':'NaN'},{'currency':'GBP'},{'timestamp':datetime(2027,3,10)},
                 {'unit_cost':Decimal('1000000000000')},{'total_cost':Decimal('0.0000001')}]:
        with pytest.raises(ValueError):SourceReplacement(**data)
