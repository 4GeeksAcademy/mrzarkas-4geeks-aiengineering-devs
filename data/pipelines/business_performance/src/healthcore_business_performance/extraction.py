"""Consistent synthetic extraction and input staging; never KPI publication."""
import json
from datetime import UTC, datetime
from uuid import NAMESPACE_URL, UUID, uuid5

from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert

from app.reporting.models import PipelineRun, PipelineRunInput
from app.telemetry.models import SourceClosureManifest
from app.telemetry.source_closure import (POLICY_HASH, UTC_MONTHS, SyntheticClosureControl, _snapshot,
    digest, month_bounds, normalized, semantic)
from app.telemetry.supply_schemas import SUPPLY_MODELS
from healthcore_business_performance.read_bounds import bounded_factory

VERSION = 'synthetic-business-extraction-v1'


def snapshot_calendar_options(start):
    """Keep 2027 checkpoint identity; explicitly select UTC months for other years."""
    return {} if start.year == 2027 else {'calendar_policy': UTC_MONTHS}


class ExtractionUnavailable(RuntimeError):
    """Safe storage failure, including an unknown commit acknowledgement."""


class ExtractionConflict(ValueError):
    """One execution UUID cannot identify different request parameters."""


def inputs_hash(rows):
    return digest(sorted([[row['semantic_key'], row['content_hash']] for row in rows]))


async def load_snapshot(factory, run_id: UUID):
    """Read and verify a committed immutable checkpoint after restart or lost ACK.

    Returns an internal reference and whitelisted canonical inputs, not an API DTO.
    """
    try:
        async with factory() as session, session.begin():
            await session.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
            run = await session.get(PipelineRun, run_id)
            if run is None:
                return None
            manifest = await session.get(SourceClosureManifest, run.manifest_id)
            if (manifest is None or manifest.input_hash != run.snapshot_hash
                or manifest.environment != run.environment or manifest.country != run.country
                or manifest.period_start.date() != run.window_start or manifest.period_end.date() != run.window_end
                or manifest.result['input_hash'] != manifest.input_hash or manifest.result['status'] != manifest.status):
                raise ExtractionUnavailable('Extraction unavailable')
            stored = (await session.scalars(select(PipelineRunInput).where(
                PipelineRunInput.run_id == run_id).order_by(PipelineRunInput.semantic_key))).all()
            rows = []
            for row in stored:
                event = SUPPLY_MODELS[row.event_type].model_validate_json(json.dumps(
                    dict(row.payload, eventId=str(row.event_id))))
                at = event.timestamp.astimezone(UTC)
                if (row.country != run.country or row.month_start != run.window_start
                    or row.clinic_id != event.properties.clinic_id or event.properties.country != run.country
                    or event.properties.environment != run.environment or row.event_time != at
                    or at.date() < run.window_start or at.date() >= run.window_end
                    or '|'.join(semantic(event)) != row.semantic_key or normalized(event) != row.payload
                    or digest(row.payload) != row.content_hash):
                    raise ExtractionUnavailable('Extraction unavailable')
                rows.append(dict(semantic_key=row.semantic_key, source_row_id=str(row.source_row_id),
                    event_id=str(row.event_id), content_hash=row.content_hash, payload=row.payload))
            if (len(rows) != run.records_processed or inputs_hash(rows) != run.input_hash
                or run.result['input_hash'] != run.input_hash or run.result['snapshot_hash'] != run.snapshot_hash
                or run.result['status'] != run.status or run.result['records_processed'] != len(rows)
                or run.result['request_hash'] != run.request_hash or run.result['run_id'] != str(run.run_id)
                or run.result['manifest_id'] != str(run.manifest_id) or run.result['country'] != run.country
                or run.result['environment'] != run.environment
                or run.status == 'Extracted' and manifest.status != 'Complete'
                or run.status == 'Incomplete' and (rows or manifest.status != 'Incomplete')):
                raise ExtractionUnavailable('Extraction unavailable')
            return {'reference': run.result, 'inputs': rows}
    except Exception:
        raise ExtractionUnavailable('Extraction unavailable') from None


async def extract_business_events(factory, *, run_id: UUID, environment: str, country: str,
                                  month_start: datetime, control: SyntheticClosureControl | None,
                                  evaluated_at: datetime):
    """One run commits its closure manifest and canonical inputs atomically.

    Repeat UUID/parameters resumes the original checkpoint, without a source scan.
    Different UUIDs retain independent snapshots; this does not claim fencing of
    a shared KPI destination. A closed manifest from another scan is never reused.
    """
    start, end = month_bounds(month_start)
    if (not isinstance(run_id, UUID) or environment not in ('development', 'test')
            or country not in ('US', 'UK') or evaluated_at.tzinfo is None):
        raise ValueError('Invalid synthetic extraction scope')
    if control is not None and (control.environment != environment or control.country != country
                               or control.month_start.astimezone(UTC) != start):
        raise ValueError('Extraction control scope mismatch')
    calendar_options = snapshot_calendar_options(start)
    request_identity = dict(environment=environment, country=country, start=start.isoformat(),
        control=control.model_dump(mode='json') if control is not None else None, version=VERSION, policy=POLICY_HASH)
    if calendar_options:
        request_identity['calendar'] = calendar_options['calendar_policy']
    request_hash = digest(request_identity)

    def confirmed(snapshot):
        if snapshot is None:
            raise ExtractionUnavailable('Extraction unavailable')
        if snapshot['reference']['request_hash'] != request_hash:
            raise ExtractionConflict('Extraction execution parameters conflict')
        return snapshot['reference']

    existing = await load_snapshot(factory, run_id)
    if existing is not None:
        return confirmed(existing)
    try:
        extracted = []
        manifest, at = await _snapshot(bounded_factory(factory), environment, country, start, end, control, evaluated_at,
                                       extracted=extracted, **calendar_options)
        rows = [dict(row, source_row_id=UUID(row['source_row_id']), event_id=UUID(row['event_id']),
                     content_hash=digest(row['payload']), run_id=run_id) for row in extracted]
        manifest_id = uuid5(NAMESPACE_URL, f'healthcore|{VERSION}|{run_id}')
        reference = dict(run_id=str(run_id), manifest_id=str(manifest_id), status='Extracted' if manifest['status'] == 'Complete' else 'Incomplete',
            phase='Extracted' if manifest['status'] == 'Complete' else 'Blocked', country=country, environment=environment,
            period=manifest['period'], snapshot_at=at.isoformat(), request_hash=request_hash,
            snapshot_hash=manifest['input_hash'], input_hash=inputs_hash(rows), records_processed=len(rows),
            reasons=manifest['reasons'], extraction_version=VERSION, policy_hash=POLICY_HASH,
            source_control=control.model_dump(mode='json') if control is not None else None,
            publication_created=False)
        async with factory() as session, session.begin():
            won = await session.scalar(insert(PipelineRun).values(run_id=run_id,
                source_instance=control.instance_id if control else None, country=country, environment=environment,
                window_start=start.date(), window_end=end.date(), started_at=at,
                status=reference['status'], request_hash=request_hash, snapshot_hash=manifest['input_hash'],
                input_hash=reference['input_hash'], records_processed=len(rows), manifest_id=manifest_id, result=reference)
                .on_conflict_do_nothing(index_elements=[PipelineRun.run_id]).returning(PipelineRun.run_id))
            if won is not None:
                # Deferred FK allows reservation before the manifest, protecting
                # concurrent same-UUID callers from mixing different snapshots.
                await session.execute(insert(SourceClosureManifest).values(id=manifest_id,
                    environment=environment, country=country, period_start=start, period_end=end,
                    snapshot_at=at, input_hash=manifest['input_hash'], status=manifest['status'], result=manifest))
                if rows:
                    await session.execute(insert(PipelineRunInput).values(rows))
    except Exception:
        raise ExtractionUnavailable('Extraction unavailable') from None
    return confirmed(await load_snapshot(factory, run_id))


async def compare_snapshots(factory, before_run_id: UUID, after_run_id: UUID):
    """Report changed supply partitions; no repair, deletion or automatic backfill."""
    before, after = await load_snapshot(factory, before_run_id), await load_snapshot(factory, after_run_id)
    return snapshot_difference(before, after)


def snapshot_difference(before, after):
    """Compare verified snapshot values without modifying immutable source history."""
    if before is None or after is None or any(item['reference']['status'] != 'Extracted' for item in (before, after)):
        raise ExtractionConflict('Comparison requires extracted snapshots')
    scope = lambda item: (item['reference']['environment'], item['reference']['country'],
                          item['reference']['source_control']['instance_id'])
    if scope(before) != scope(after):
        raise ExtractionConflict('Snapshot comparison scope conflict')
    old = {row['semantic_key']: row for row in before['inputs']}
    new = {row['semantic_key']: row for row in after['inputs']}
    added, removed = set(new) - set(old), set(old) - set(new)
    changed = {key for key in set(old) & set(new) if old[key]['content_hash'] != new[key]['content_hash']}
    affected = set()
    for index, keys in ((old, removed | changed), (new, added | changed)):
        for key in keys:
            value = index[key]['payload']
            affected.add((value['properties']['clinic_id'], value['properties']['country'], value['timestamp'][:7] + '-01'))
    return dict(added=len(added), removed=len(removed), changed=len(changed),
        affected_periods=[dict(clinic_id=clinic, country=country, month_start=month)
                          for clinic, country, month in sorted(affected)], publication_created=False)
