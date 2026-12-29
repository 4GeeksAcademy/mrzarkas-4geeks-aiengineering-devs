"""Trusted local multi-month replay; each monthly publication remains atomic.

This is an operator API, not an HTTP endpoint or a source correction mechanism.
It uses existing controls/checkpoints and never modifies telemetry or Inventory.
"""
from datetime import UTC, date, datetime
from uuid import UUID, uuid5

from healthcore_business_performance.extraction import (
    ExtractionConflict, ExtractionUnavailable, extract_business_events,
    load_snapshot, snapshot_difference,
)
from healthcore_business_performance.metrics import MetricsInvalid
from healthcore_business_performance.publication import (
    PublicationConflict, PublicationUnavailable, WindowBusy, acquire_window,
    publish_business_metrics, read_publication, release_window,
)
from healthcore_business_performance.transformation import TransformationUnavailable, transform_business_metrics
from app.telemetry.source_closure import SyntheticClosureControl


def next_month(start: date) -> date:
    return date(start.year + (start.month == 12), start.month % 12 + 1, 1)


def plan_months(batch_id: UUID, environment: str, country: str, month_starts):
    """Stable per-country/month identity; no database mutation."""
    if not isinstance(batch_id, UUID) or environment not in {'development', 'test'} or country not in {'US', 'UK'}:
        raise ValueError('Synthetic backfill scope required')
    starts = tuple(month_starts)
    if not starts or any(type(start) is not date or start.day != 1 or start.year != 2027 for start in starts):
        raise ValueError('Supported first-day months required')
    return tuple(dict(month_start=start, month_end=next_month(start),
        run_id=uuid5(batch_id, f'{environment}|{country}|{start.isoformat()}')) for start in sorted(set(starts)))


def changed_months(before, after):
    """Include old and new partitions, including removed facts, without repair."""
    difference = snapshot_difference(before, after)
    return tuple(sorted({date.fromisoformat(row['month_start']) for row in difference['affected_periods']}))


async def reprocess_months(factory, *, batch_id: UUID, environment: str, country: str,
                          month_starts, controls, evaluated_at: datetime):
    """Resume verified months; a partial batch never claims overall Completed.

    Missing coverage yields Incomplete, not zero. Manual evidence is required for
    supplied controls. A new batch UUID is needed to observe corrected/new source
    data after an immutable checkpoint. No atomicity across different months is
    promised; the result exposes every month and preserves successful checkpoints.
    """
    windows = plan_months(batch_id, environment, country, month_starts)
    if not isinstance(evaluated_at, datetime) or evaluated_at.tzinfo is None or evaluated_at.utcoffset() is None:
        raise ValueError('Aware evaluation time required')
    at = evaluated_at.astimezone(UTC)
    if any(at.date() < window['month_end'] for window in windows):
        raise ValueError('Closed months required')
    approved = {}
    instances = set()
    for window in windows:
        start = window['month_start']
        value = controls.get(start)
        if value is not None:
            value = SyntheticClosureControl.model_validate(value)
            if (value.environment != environment or value.country != country
                or value.month_start.astimezone(UTC).date() != start or value.manual_backfill_digest is None):
                raise ValueError('Manual backfill control scope required')
            instances.add(value.instance_id)
        approved[start] = value
    if len(instances) > 1:
        raise ValueError('One source instance required')
    revision_controls = [value for value in approved.values() if value is not None and value.revisions]
    if revision_controls:
        from healthcore_business_performance.source_revisions import SourceRevisionInvalid, revision_months
        from app.telemetry.source_closure import digest
        try:
            seed = revision_controls[0]
            needed = await revision_months(factory, seed)
            chain = digest([row.model_dump(mode='json') for row in seed.revisions])
            if not needed.issubset(approved) or any(approved[start] is None or
                    digest([row.model_dump(mode='json') for row in approved[start].revisions]) != chain for start in needed):
                raise SourceRevisionInvalid('REVISION_WINDOWS_REQUIRED')
            if any(row.projected_expected is None for start in needed for row in approved[start].clinics):
                raise SourceRevisionInvalid('REVISION_PROJECTION_NOT_DECLARED')
        except SourceRevisionInvalid as error:
            return dict(batch_id=str(batch_id), country=country, status='Incomplete', months=[dict(
                run_id=str(window['run_id']), country=country, month_start=window['month_start'].isoformat(),
                status='Incomplete', error_code=str(error)) for window in windows])

    results = []
    for window in windows:
        run_id, start, lease = window['run_id'], window['month_start'], None
        result = dict(run_id=str(run_id), country=country, month_start=start.isoformat(),
                      status='Failed', error_code='BACKFILL_UNAVAILABLE')
        try:
            # Validate the immutable request/control identity even on a completed
            # replay. A marker must not conceal changed parameters for this UUID.
            extracted = await extract_business_events(factory, run_id=run_id, environment=environment,
                country=country, month_start=datetime(start.year, start.month, 1, tzinfo=UTC),
                control=approved[start], evaluated_at=at)
            if extracted['status'] == 'Incomplete':
                result.update(status='Incomplete', error_code='SOURCE_INCOMPLETE')
                results.append(result)
                continue
            publication = await read_publication(factory, run_id)
            if publication is None:
                await transform_business_metrics(factory, run_id)
                lease = await acquire_window(factory, run_id)
                publication = await publish_business_metrics(factory, run_id, lease=lease, evaluated_at=at)
            result.update(status='Completed', error_code=None, publication=publication)
        except WindowBusy:
            result.update(status='Pending', error_code='WINDOW_BUSY')
        except (ExtractionConflict, MetricsInvalid, PublicationConflict):
            result.update(status='Incomplete', error_code='SOURCE_OR_WINDOW_CONFLICT')
        except (ExtractionUnavailable, TransformationUnavailable, PublicationUnavailable):
            # An unknown commit acknowledgement must be resolved from the marker.
            try:
                publication = await read_publication(factory, run_id)
            except PublicationUnavailable:
                publication = None
            if publication is not None:
                result.update(status='Completed', error_code=None, publication=publication)
        finally:
            if lease is not None and result['status'] != 'Completed':
                try:
                    await release_window(factory, lease)
                except (PublicationConflict, PublicationUnavailable):
                    pass  # CAS/expiry retain exclusion; never bypass ownership.
        results.append(result)
    return dict(batch_id=str(batch_id), country=country,
                status='Completed' if all(row['status'] == 'Completed' for row in results) else 'Incomplete',
                months=results)


async def reprocess_changed_snapshots(factory, *, before_run_id, after_run_id, **kwargs):
    """Select both affected months from verified snapshots, then scan fresh source."""
    before = await load_snapshot(factory, before_run_id)
    after = await load_snapshot(factory, after_run_id)
    starts = changed_months(before, after)
    if before['reference']['country'] != kwargs['country'] or before['reference']['environment'] != kwargs['environment']:
        raise ExtractionConflict('Backfill comparison scope conflict')
    instance = str(before['reference']['source_control']['instance_id'])
    for start in starts:
        value = kwargs['controls'].get(start)
        if value is not None and str(SyntheticClosureControl.model_validate(value).instance_id) != instance:
            raise ExtractionConflict('Backfill source instance conflict')
    if not starts:
        return dict(batch_id=str(kwargs['batch_id']), country=kwargs['country'], status='NoChanges', months=[])
    return await reprocess_months(factory, month_starts=starts, **kwargs)
