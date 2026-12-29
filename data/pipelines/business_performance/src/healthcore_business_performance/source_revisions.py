"""Verified synthetic correction projections; immutable source remains untouched."""
import json
from copy import deepcopy
from datetime import UTC, date, datetime
from uuid import UUID

from healthcore_business_performance.extraction import load_snapshot
from app.telemetry.source_closure import (
    NAMES, POLICY_HASH, SyntheticClosureControl, _canonical_snapshot, _source_session,
    digest, month_bounds, normalized, quality, semantic,
)
from app.telemetry.supply_schemas import SUPPLY_MODELS


class SourceRevisionInvalid(ValueError):
    pass


def plain_control(control):
    return control.model_copy(update={'revisions': (), 'clinics': tuple(
        row.model_copy(update={'projected_expected': None}) for row in control.clinics)})


def event_from_row(row):
    return SUPPLY_MODELS[row['payload']['event_type']].model_validate_json(
        json.dumps(dict(row['payload'], eventId=row['event_id'])))


def replace_event(event, revision):
    if digest(normalized(event)) != revision.from_hash:
        raise SourceRevisionInvalid('REVISION_HASH_CONFLICT')
    value = event.model_dump(mode='json')
    replacement = revision.replacement.model_dump(mode='json', exclude_none=True)
    if 'timestamp' in replacement:
        value['timestamp'] = replacement.pop('timestamp')
    if event.event_type != NAMES[0] and {'unit_cost', 'total_cost'} & replacement.keys():
        raise SourceRevisionInvalid('REVISION_FIELD_CONFLICT')
    if event.event_type != NAMES[1] and 'department' in replacement:
        raise SourceRevisionInvalid('REVISION_FIELD_CONFLICT')
    value['properties'].update(replacement)
    try:
        result = SUPPLY_MODELS[event.event_type].model_validate_json(json.dumps(value))
    except Exception:
        raise SourceRevisionInvalid('REVISION_QUALITY_INVALID') from None
    if not quality(result):
        raise SourceRevisionInvalid('REVISION_QUALITY_INVALID')
    return result


async def revision_groups(factory, control):
    """Load verified immutable anchors and apply the explicit ordered hash chain."""
    anchors, groups = {}, {}
    for revision in control.revisions:
        if revision.source_run_id not in anchors:
            try:
                anchor = await load_snapshot(factory, revision.source_run_id)
            except Exception:
                raise SourceRevisionInvalid('REVISION_ANCHOR_INVALID') from None
            if anchor is None or anchor['reference']['status'] != 'Extracted':
                raise SourceRevisionInvalid('REVISION_ANCHOR_MISSING')
            original = SyntheticClosureControl.model_validate(anchor['reference']['source_control'])
            if (original.revisions or original.environment != control.environment or original.country != control.country
                    or original.instance_id != control.instance_id):
                raise SourceRevisionInvalid('REVISION_SOURCE_SCOPE_CONFLICT')
            anchors[revision.source_run_id] = (anchor, original)
        anchor, original = anchors[revision.source_run_id]
        matches = [row for row in anchor['inputs'] if row['semantic_key'] == revision.semantic_key]
        if len(matches) != 1:
            raise SourceRevisionInvalid('REVISION_ANCHOR_MISSING')
        identity = revision.semantic_key
        if identity not in groups:
            row = deepcopy(matches[0])
            event = event_from_row(row)
            groups[identity] = dict(anchor=revision.source_run_id, row=row, original=event, event=event)
        group = groups[identity]
        if group['anchor'] != revision.source_run_id:
            raise SourceRevisionInvalid('REVISION_SOURCE_SCOPE_CONFLICT')
        group['event'] = replace_event(group['event'], revision)
    for group in groups.values():
        props = group['event'].properties
        if props.country != control.country or props.jurisdiction != control.country or props.clinic_id not in {
                row.clinic_id for row in control.clinics}:
            raise SourceRevisionInvalid('REVISION_TARGET_SCOPE_CONFLICT')
    return anchors, groups


async def revision_months(factory, control):
    _, groups = await revision_groups(factory, control)
    return {date(event.timestamp.astimezone(UTC).year, event.timestamp.astimezone(UTC).month, 1)
            for group in groups.values() for event in (group['original'], group['event'])}


async def revision_snapshot(factory, environment, country, start, end, control, now, *, extracted=None):
    """One RO/RR source transaction covers the target and all origin months."""
    base_rows = []
    async with _source_session(factory) as session:
        base, at = await _canonical_snapshot(factory, environment, country, start, end,
            plain_control(control), now, extracted=base_rows, read_session=session)
        if base['status'] != 'Complete':
            return base, at
        try:
            anchors, groups = await revision_groups(factory, control)
            source_hashes = {}
            for run_id, (anchor, original) in anchors.items():
                origin_start, origin_end = month_bounds(original.month_start)
                fresh, _ = await _canonical_snapshot(factory, environment, country, origin_start, origin_end,
                    plain_control(original), now, read_session=session)
                if fresh['status'] != 'Complete' or fresh['input_hash'] != anchor['reference']['snapshot_hash']:
                    raise SourceRevisionInvalid('REVISION_SOURCE_CHANGED')
                source_hashes[str(run_id)] = fresh['input_hash']
            rows = {row['semantic_key']: row for row in base_rows}
            for key, group in groups.items():
                original, event = group['original'], group['event']
                if start <= original.timestamp.astimezone(UTC) < end:
                    previous = rows.pop(key, None)
                    if previous is None or previous['payload'] != normalized(original):
                        raise SourceRevisionInvalid('REVISION_SOURCE_CHANGED')
                if start <= event.timestamp.astimezone(UTC) < end:
                    props = event.properties
                    if props.country != country or props.jurisdiction != country or props.clinic_id not in {
                            row.clinic_id for row in control.clinics}:
                        raise SourceRevisionInvalid('REVISION_TARGET_SCOPE_CONFLICT')
                    key_after = '|'.join(semantic(event))
                    if key_after in rows:
                        raise SourceRevisionInvalid('REVISION_IDENTITY_CONFLICT')
                    rows[key_after] = dict(source_row_id=group['row']['source_row_id'], event_id=str(event.eventId),
                        semantic_key=key_after, event_type=event.event_type, event_time=event.timestamp.astimezone(UTC),
                        clinic_id=props.clinic_id, country=country, month_start=start.date(), payload=normalized(event))
            counts = {str(row.clinic_id): [0, 0, 0, 0] for row in control.clinics}
            for row in rows.values():
                counts[str(row['clinic_id'])][NAMES.index(row['event_type'])] += 1
            if any(row.projected_expected is None or tuple(counts[str(row.clinic_id)]) != row.projected_expected
                   for row in control.clinics):
                raise SourceRevisionInvalid('REVISION_PROJECTION_NOT_RECONCILED')
            source_counts = base['sources']
            projected_counts = {name: dict(expected=sum(row.projected_expected[index] for row in control.clinics),
                captured=sum(values[index] for values in counts.values()), identical_duplicates=0, pending=0)
                for index, name in enumerate(NAMES)}
            signature = digest(dict(base=base['input_hash'], controls=control.model_dump(mode='json'),
                anchors=source_hashes, rows=sorted([[key, digest(row['payload'])] for key, row in rows.items()]),
                policy=POLICY_HASH))
            result = dict(base, input_hash=signature, sources=projected_counts, canonical_sources=source_counts,
                revision_policy=control.revision_policy, revision_anchors=source_hashes,
                revision_digest=digest([row.model_dump(mode='json') for row in control.revisions]),
                contract_version='synthetic-source-revision-v1')
            if extracted is not None:
                extracted.extend(rows[key] for key in sorted(rows))
            return result, at
        except SourceRevisionInvalid as error:
            reason = str(error)
        except Exception:
            reason = 'SOURCE_REVISION_INVALID'
    return dict(base, status='Incomplete', reasons=sorted(set(base['reasons']) | {reason}),
                input_hash=digest(dict(base=base['input_hash'], control=control.model_dump(mode='json'), reason=reason))), at
