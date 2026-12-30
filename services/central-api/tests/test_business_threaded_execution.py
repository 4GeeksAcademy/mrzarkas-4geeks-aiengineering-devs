"""Prefect bootstrap cannot block ASGI; cancellation waits for worker cleanup."""
import asyncio
import threading
from types import SimpleNamespace
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import create_async_engine

from healthcore_business_performance import orchestration, threaded_execution
from healthcore_business_performance.execution_context import session_factory


def setup(monkeypatch):
    bind=create_async_engine('postgresql+asyncpg://localhost/synthetic_worker')
    disposed=[]
    async def dispose():disposed.append(True)
    local=object()
    monkeypatch.setattr(threaded_execution,'create_async_engine',lambda *a,**k:SimpleNamespace(dispose=dispose))
    monkeypatch.setattr(threaded_execution,'async_sessionmaker',lambda *a,**k:local)
    return SimpleNamespace(kw={'bind':bind}),bind,local,disposed


def test_synchronous_bootstrap_runs_outside_main_loop(monkeypatch):
    factory,bind,local,disposed=setup(monkeypatch)
    started,gate=threading.Event(),threading.Event()
    main_thread=threading.get_ident()
    async def execute(run_id):
        assert threading.get_ident()!=main_thread and session_factory.get() is local
        started.set()
        assert gate.wait(2), 'Main event loop must release the simulated synchronous bootstrap'
        return {'status':'Completed'}
    monkeypatch.setattr(orchestration,'execute',execute)
    async def run():
        work=asyncio.create_task(threaded_execution.execute_threaded(uuid4(),factory))
        assert await asyncio.to_thread(started.wait,2)
        await asyncio.sleep(0)
        gate.set()
        assert await work=={'status':'Completed'}
        assert session_factory.get() is None and disposed==[True]
        await bind.dispose()
    asyncio.run(run())


def test_cancellation_stops_worker_before_returning(monkeypatch):
    factory,bind,local,disposed=setup(monkeypatch)
    started,stopped=threading.Event(),threading.Event()
    async def execute(run_id):
        started.set()
        try:await asyncio.Event().wait()
        finally:stopped.set()
    monkeypatch.setattr(orchestration,'execute',execute)
    async def run():
        work=asyncio.create_task(threaded_execution.execute_threaded(uuid4(),factory))
        assert await asyncio.to_thread(started.wait,2)
        work.cancel()
        with pytest.raises(asyncio.CancelledError):await work
        assert stopped.is_set() and disposed==[True]
        await bind.dispose()
    asyncio.run(run())
