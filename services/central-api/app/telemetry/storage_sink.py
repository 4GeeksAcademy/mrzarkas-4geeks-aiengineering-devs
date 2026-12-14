"""Adapter for existing trusted process-local sinks, never an HTTP bypass."""
import logging

from app.telemetry.schemas import TelemetryReceipt
from app.telemetry.storage import store_batch
from app.telemetry.storage_schemas import EventIngress
from app.telemetry.validation import validate_events


async def receive_internal(body: bytes, allowed_events: frozenset, logger: logging.Logger) -> TelemetryReceipt:
    if len(body) > 48 * 1024:
        raise ValueError('Telemetry payload too large')
    raw = EventIngress.model_validate_json(body)
    batch = validate_events(raw.events)
    if any(event.event_type not in allowed_events for event in batch.events):
        raise ValueError('Event producer unavailable')
    result = await store_batch(batch, include_request_id=True)
    logger.info('Telemetry received count=%d stored=%d rejected=%d event_types=%s',
                result.received, result.stored, result.rejected,
                ','.join(sorted({event.event_type for event in batch.events})))
    return TelemetryReceipt(received=result.received)
