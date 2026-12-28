"""Cooperative liveness for the existing synthetic worker reservation."""
import asyncio
from datetime import timedelta

from sqlalchemy import func, update

from app.reporting.models import ReportingRequest

HEARTBEAT_SECONDS = 30
RENEWAL_TIMEOUT_SECONDS = 10


class WorkerLeaseLost(RuntimeError):
    def __init__(self):
        super().__init__('WORKER_LEASE_LOST')


async def renew(factory, run_id, token, environment, lease_seconds):
    async with factory() as session, session.begin():
        result = await session.execute(update(ReportingRequest).where(
            ReportingRequest.run_id == run_id,
            ReportingRequest.environment == environment,
            ReportingRequest.status == 'Running',
            ReportingRequest.worker_token == token,
            ReportingRequest.lease_until > func.clock_timestamp(),
        ).values(lease_until=func.clock_timestamp() + timedelta(seconds=lease_seconds),
                 heartbeat_at=func.clock_timestamp()))
        return result.rowcount == 1


async def run_reserved(factory, run_id, token, environment, lease_seconds, work):
    """Cancel cooperative work if its CAS renewal fails; expose no DB errors."""
    async def checked_renew():
        try:
            async with asyncio.timeout(RENEWAL_TIMEOUT_SECONDS):
                valid = await renew(factory, run_id, token, environment, lease_seconds)
        except Exception:
            raise WorkerLeaseLost() from None
        if not valid:
            raise WorkerLeaseLost()

    await checked_renew()  # Refuse stale ownership before starting work.

    async def heartbeat():
        while True:
            await asyncio.sleep(HEARTBEAT_SECONDS)
            await checked_renew()

    execution = asyncio.create_task(work())
    pulse = asyncio.create_task(heartbeat())
    try:
        done, _ = await asyncio.wait((execution, pulse), return_when=asyncio.FIRST_COMPLETED)
        if pulse in done:
            await pulse
        return await execution
    finally:
        execution.cancel()
        pulse.cancel()
        await asyncio.gather(execution, pulse, return_exceptions=True)
