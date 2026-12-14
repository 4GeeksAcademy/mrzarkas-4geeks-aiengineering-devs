"""One PostgreSQL VALUES statement for the valid rows of a batch."""
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.telemetry.models import TelemetryRecord


async def insert_rows(session: AsyncSession, rows: list[dict]) -> None:
    if rows:
        await session.execute(insert(TelemetryRecord).values(rows))
