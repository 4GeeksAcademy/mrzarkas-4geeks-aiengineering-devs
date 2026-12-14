"""Validate raw elements independently against the existing discriminated union."""
import json

from pydantic import TypeAdapter, ValidationError

from app.telemetry.schemas import TelemetryEvent
from app.telemetry.storage_schemas import ValidatedBatch

EVENT_ADAPTER = TypeAdapter(TelemetryEvent)
MAX_EVENT_BYTES = 2048


def validate_events(raw_events: list) -> ValidatedBatch:
    events = []
    for raw in raw_events:
        try:
            # Bound the original element, not a sanitized projection of it.
            body = json.dumps(raw, allow_nan=False, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
            if len(body) > MAX_EVENT_BYTES:
                continue
            event = EVENT_ADAPTER.validate_python(raw)
        except (ValidationError, ValueError, TypeError, RecursionError, UnicodeError):
            continue
        events.append(event)
    return ValidatedBatch(received=len(raw_events), events=tuple(events))
