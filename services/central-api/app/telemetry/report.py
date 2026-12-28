"""Bounded per-process 60-second cache for the synthetic general technical report."""
import asyncio
from collections import OrderedDict
from datetime import UTC, datetime, timedelta
from time import monotonic

from pydantic import BaseModel, ConfigDict
from sqlalchemy import text

from app.db import session as database
from app.telemetry import analysis
from app.telemetry.storage import StorageUnavailable


class TechnicalMetrics(BaseModel):
    model_config = ConfigDict(extra='forbid')
    events_per_day: list[dict]
    error_rate_by_type: list[dict]
    api_latency_per_day: list[dict]


class TechnicalReport(BaseModel):
    model_config = ConfigDict(extra='forbid')
    period: dict[str, datetime]
    metrics: TechnicalMetrics


class ReportCache:
    def __init__(self):
        self.entries = OrderedDict()
        self.lock = asyncio.Lock()

    async def get(self, start_date: datetime | None, end_date: datetime | None,
                  environment: str) -> dict:
        # Missing parameters are part of the request key; do not generate a new
        # microsecond-resolution default window on every cache lookup.
        key = (start_date, end_date, environment, 'general')
        async with self.lock:
            existing = self.entries.get(key)
            if existing and monotonic() < existing[0]:
                self.entries.move_to_end(key)
                return existing[1]
            now = datetime.now(UTC)
            start = start_date or now - timedelta(days=7)
            end = end_date or now
            if start >= end:
                raise ValueError('Invalid report period')
            value = await build_report(start, end, environment)
            self.entries[key] = (monotonic() + 60, value)
            self.entries.move_to_end(key)
            while len(self.entries) > 128:
                self.entries.popitem(last=False)
            return value


async def build_report(start_date: datetime, end_date: datetime, environment: str) -> dict:
    if database.SessionLocal is None:
        raise StorageUnavailable('Telemetry storage unavailable')
    async with database.SessionLocal() as session, session.begin():
        await session.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY'))
        events = await analysis.events_per_day(session, start_date, end_date, environment)
        errors = await analysis.error_rate_by_type(session, start_date, end_date, environment)
        latency = await analysis.api_latency_per_day(session, start_date, end_date, environment)
    return {'period': {'from': start_date, 'to': end_date}, 'metrics': {
        'events_per_day': events, 'error_rate_by_type': errors, 'api_latency_per_day': latency}}


cache = ReportCache()
