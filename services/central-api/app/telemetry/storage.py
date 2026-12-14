"""Own a batch transaction and acknowledge storage only after its commit."""
from sqlalchemy.exc import SQLAlchemyError

from app.db import session as database
from app.telemetry.mapping import map_event
from app.telemetry.repository import insert_rows
from app.telemetry.storage_schemas import StorageResult, ValidatedBatch


class StorageUnavailable(RuntimeError):
    """Safe boundary error; database parameters never reach the HTTP response."""


async def store_rows(rows: list[dict]) -> None:
    if not rows:
        return
    if database.SessionLocal is None:
        raise StorageUnavailable('Telemetry storage unavailable')
    try:
        async with database.SessionLocal() as session:
            async with session.begin():
                await insert_rows(session, rows)
    except (SQLAlchemyError, OSError, TimeoutError):
        raise StorageUnavailable('Telemetry storage unavailable') from None


async def store_batch(batch: ValidatedBatch, *, include_request_id: bool = False) -> StorageResult:
    rows = [map_event(event, include_request_id=include_request_id) for event in batch.events]
    await store_rows(rows)
    # store_rows has returned from session.begin(), including its COMMIT.
    return StorageResult(received=batch.received, stored=len(rows), rejected=batch.received - len(rows))
