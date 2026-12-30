"""An API worker closes only its own ephemeral orchestration server."""
import asyncio
from types import SimpleNamespace

import pytest

from app.db import session as database
from healthcore_business_performance import jobs


@pytest.mark.parametrize('url,running,closed', [(None,False,True),(None,True,False),('http://localhost:4200',False,False)])
def test_worker_server_ownership(monkeypatch, url, running, closed):
    from prefect import settings
    from prefect.server.api import server
    calls=[]
    class LocalServer:
        def __init__(self):self.running=running
        def stop(self):calls.append('stop')
    monkeypatch.setattr(server,'SubprocessASGIServer',LocalServer)
    monkeypatch.setattr(settings,'get_current_settings',lambda:SimpleNamespace(api=SimpleNamespace(url=url)))
    monkeypatch.setattr(jobs,'get_settings',lambda:SimpleNamespace(app_environment='test'))
    monkeypatch.setattr(database,'SessionLocal',object())
    async def run():
        task=jobs.start()
        await jobs.stop(task)  # Cancel before any DB work; test only ownership.
    asyncio.run(run())
    assert bool(calls) is closed
