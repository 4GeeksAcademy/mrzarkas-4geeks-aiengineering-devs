"""Keep local Prefect bootstrap and computation off the ASGI event loop."""
import asyncio
import threading

from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from healthcore_business_performance.execution_context import session_factory


async def execute_threaded(run_id, factory):
    """Use the same DB identity with an independent loop/pool and cooperative cancel."""
    ready, cancelled, state = threading.Event(), threading.Event(), {}
    def worker():
        async def run():
            state.update(loop=asyncio.get_running_loop(), task=asyncio.current_task())
            ready.set()
            if cancelled.is_set():
                raise asyncio.CancelledError()
            bind = getattr(factory, 'kw', {}).get('bind')
            if not isinstance(bind, AsyncEngine) or bind.url.host not in ('127.0.0.1','localhost','::1'):
                raise RuntimeError('LOCAL_EXECUTION_FACTORY_REQUIRED')
            # Never share pooled asyncpg connections between ASGI and worker
            # event loops. This is the already-authorized factory's exact URL.
            engine = create_async_engine(bind.url, pool_pre_ping=True)
            token = session_factory.set(async_sessionmaker(engine, expire_on_commit=False))
            try:
                from healthcore_business_performance.orchestration import execute
                return await execute(run_id)
            finally:
                session_factory.reset(token)
                await engine.dispose()
        return asyncio.run(run())
    work = asyncio.create_task(asyncio.to_thread(worker))
    try:
        return await asyncio.shield(work)
    except asyncio.CancelledError:
        cancelled.set()  # Also handles cancellation before the thread starts.
        await asyncio.to_thread(ready.wait, 5)
        if ready.is_set():
            try:
                state['loop'].call_soon_threadsafe(state['task'].cancel)
            except RuntimeError:
                pass  # The worker already completed and closed its loop.
        try:
            await asyncio.shield(work)
        except BaseException:
            pass
        raise  # Dispatcher recovery runs after the worker stopped, not beside it.
