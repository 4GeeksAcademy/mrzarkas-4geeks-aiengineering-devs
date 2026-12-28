"""One PostgreSQL VALUES statement for the valid rows of a batch."""
import hashlib
import json
from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.telemetry.models import TelemetryIngestion, TelemetryRecord


async def insert_rows(session: AsyncSession, rows: list[dict]) -> None:
    if rows:
        await session.execute(insert(TelemetryRecord).values(rows))


def content_hash(row: dict) -> str:
    """Hash the normalized persistent projection, independent of generated row ID."""
    content = {key: row[key] for key in ('timestamp', 'service', 'event_type', 'level', 'value', 'message', 'tags')}
    content['timestamp'] = content['timestamp'].astimezone(UTC).isoformat()
    # PostgreSQL NUMERIC strips trailing zeroes, which are not a content change.
    if content['value'] is not None:
        content['value'] = str(content['value'].normalize())
    return hashlib.sha256(json.dumps(content, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


async def persist_idempotent(session: AsyncSession, rows: list[dict], received_at: datetime) -> int:
    """Return conflicting item count. Caller owns the transaction and commit.

    PostgreSQL unique-key arbitration survives restarts and ambiguous timeouts.
    Reserve in UUID order so overlapping batches acquire locks consistently.
    Identical historical copies are adopted with unknown receipt time; they are
    never deleted. A conflicting historical identity cannot be silently adopted.
    """
    first = {}
    for row in rows:
        first.setdefault(UUID(row['tags']['eventId']), row)
    ids = sorted(first)
    legacy = list((await session.scalars(select(TelemetryRecord).where(
        or_(*(TelemetryRecord.tags.contains({'eventId': str(value)}) for value in ids))))).all())
    historical = {}
    for record in legacy:
        identity = UUID(record.tags['eventId'])
        projection = {column.name: getattr(record, column.name) for column in TelemetryRecord.__table__.columns}
        historical.setdefault(identity, []).append((record.id, content_hash(projection)))
    reservations, pending, blocked = [], {}, set()
    for identity in ids:
        previous = historical.get(identity, [])
        if len({digest for _, digest in previous}) > 1:
            blocked.add(identity)
            continue
        row = dict(first[identity], id=uuid4())
        record_id, digest = min(previous) if previous else (row['id'], content_hash(row))
        reservations.append(dict(event_id=identity, record_id=record_id, content_hash=digest,
                                 received_at=None if previous else received_at))
        if not previous:
            pending[identity] = row
    inserted = set()
    if reservations:
        inserted = set((await session.scalars(insert(TelemetryIngestion).values(reservations)
            .on_conflict_do_nothing(index_elements=[TelemetryIngestion.event_id])
            .returning(TelemetryIngestion.event_id))).all())
    ledger = {entry.event_id: entry for entry in (await session.scalars(
        select(TelemetryIngestion).where(TelemetryIngestion.event_id.in_(ids)))).all()}
    await insert_rows(session, [pending[key] for key in ids if key in inserted and key in pending])
    return sum(UUID(row['tags']['eventId']) in blocked
               or UUID(row['tags']['eventId']) not in ledger
               or content_hash(row) != ledger[UUID(row['tags']['eventId'])].content_hash
               for row in rows)
