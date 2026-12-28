"""Technical metrics over persisted events; SQL window first, vectorized Pandas next."""
from datetime import datetime

import pandas as pd
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.telemetry.models import TelemetryRecord
from app.telemetry.repository import content_hash
from app.telemetry.storage import StorageUnavailable

TECHNICAL_TYPES = ('navigation_viewed', 'frontend_timing_measured',
                   'application_error_observed', 'session_started', 'session_ended',
                   'api_request_completed', 'service_health_checked',
                   'authentication_failed', 'authentication_succeeded',
                   'telemetry_contract_rejected', 'telemetry_delivery_failed')


async def load_events(session: AsyncSession, start_date: datetime, end_date: datetime,
                      event_types: tuple[str, ...], environment: str) -> pd.DataFrame:
    """General technical scope only; never fetch all rows or clinical events."""
    result = await session.scalars(select(TelemetryRecord).where(
        TelemetryRecord.timestamp >= start_date, TelemetryRecord.timestamp < end_date,
        TelemetryRecord.event_type.in_(event_types),
        TelemetryRecord.tags['jurisdiction'].astext.is_(None),
        TelemetryRecord.tags['environment'].astext == environment)
        .order_by(TelemetryRecord.timestamp, TelemetryRecord.id))
    canonical = {}
    for row in result:
        projection = {column.name: getattr(row, column.name) for column in TelemetryRecord.__table__.columns}
        key = row.tags.get('eventId') or str(row.id)
        digest = content_hash(projection)
        if key in canonical and canonical[key][0] != digest:
            raise StorageUnavailable('Telemetry historical identity conflict')
        canonical.setdefault(key, (digest, projection))
    return pd.DataFrame([value[1] for value in canonical.values()],
                        columns=['timestamp', 'event_type', 'level', 'value', 'tags'])


def date_dimension(frame: pd.DataFrame) -> pd.DataFrame:
    frame['timestamp'] = pd.to_datetime(frame['timestamp'], utc=True)
    frame['date'] = frame['timestamp'].dt.strftime('%Y-%m-%d')
    return frame


async def events_per_day(session: AsyncSession, start_date: datetime, end_date: datetime,
                         environment: str) -> list[dict]:
    """Count persisted technical facts by UTC date and type, once per eventId."""
    frame = await load_events(session, start_date, end_date, TECHNICAL_TYPES, environment)
    if frame.empty:
        return []
    frame = date_dimension(frame)
    return frame.groupby(['date', 'event_type']).size().rename('count').reset_index().to_dict(orient='records')


async def error_rate_by_type(session: AsyncSession, start_date: datetime, end_date: datetime,
                              environment: str) -> list[dict]:
    """Failures / observations by type and day; do not mistake all-info mapping for success."""
    types = ('api_request_completed', 'application_error_observed', 'service_health_checked')
    frame = await load_events(session, start_date, end_date, types, environment)
    if frame.empty:
        return []
    tags = pd.json_normalize(frame['tags']).reindex(frame.index)
    status = pd.to_numeric(tags.get('statusCode', pd.Series(index=frame.index, dtype=float)), errors='coerce')
    outcome = tags.get('outcome', pd.Series(index=frame.index, dtype=object))
    frame['is_error'] = (frame['level'].eq('error') | frame['event_type'].eq('application_error_observed')
                         | status.ge(400) | outcome.isin(['failed', 'timeout']))
    frame = date_dimension(frame)
    grouped = frame.groupby(['date', 'event_type'])['is_error'].agg(errors='sum', total='count').reset_index()
    grouped['error_rate'] = grouped['errors'] / grouped['total']
    return grouped.to_dict(orient='records')


async def api_latency_per_day(session: AsyncSession, start_date: datetime, end_date: datetime,
                               environment: str) -> list[dict]:
    """Mean nonnegative durationMs by UTC day and approved route; null dimensions excluded."""
    frame = await load_events(session, start_date, end_date, ('api_request_completed',), environment)
    if frame.empty:
        return []
    tags = pd.json_normalize(frame['tags']).reindex(frame.index)
    frame['route'] = tags.get('route', pd.Series(index=frame.index, dtype=object))
    frame['duration_ms'] = pd.to_numeric(tags.get('durationMs', pd.Series(index=frame.index, dtype=float)), errors='coerce')
    frame = frame.dropna(subset=['route', 'duration_ms'])
    frame = frame[frame['duration_ms'].ge(0)]
    frame = date_dimension(frame)
    return frame.groupby(['date', 'route'])['duration_ms'].agg(
        mean_duration_ms='mean', count='count').reset_index().to_dict(orient='records')
