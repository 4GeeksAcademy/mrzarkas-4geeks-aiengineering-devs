"""HTTP and deterministic TTL tests; database metrics have separate real SQL tests."""
import asyncio
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from app.auth.security import create_access_token
from app.main import app
from app.telemetry import report, router
from app.core.config import Settings


def test_cache_default_explicit_normalization_expiry_and_concurrency(monkeypatch):
    async def run():
        calls = []
        clock = [100.0]
        async def build(start, end, environment):
            calls.append((start, end, environment))
            await asyncio.sleep(0)
            return {'period': {'from': start, 'to': end}, 'metrics': {}}
        monkeypatch.setattr(report, 'build_report', build)
        monkeypatch.setattr(report, 'monotonic', lambda: clock[0])
        cache = report.ReportCache()
        values = await asyncio.gather(*(cache.get(None, None, 'test') for _ in range(5)))
        assert len(calls) == 1 and values[0] == values[4]
        assert calls[0][1] - calls[0][0] == timedelta(days=7)
        clock[0] = 159.99
        assert await cache.get(None, None, 'test') == values[0]
        clock[0] = 160
        await cache.get(None, None, 'test')
        assert len(calls) == 2
        await cache.get(None, None, 'development')
        assert len(calls) == 3
        for index in range(130):
            start = datetime(2026, 1, 1, tzinfo=UTC) + timedelta(days=index)
            await cache.get(start, start + timedelta(days=1), 'test')
        assert len(cache.entries) == 128
    asyncio.run(run())


def test_http_auth_dates_safe_failures_and_report_shape(monkeypatch):
    async def run():
        monkeypatch.setattr(router, 'get_settings', lambda: Settings(_env_file=None, app_environment='test'))
        # Authentication module uses the same configured JWT secret from the runner.
        calls = []
        async def build(start, end, environment):
            calls.append((start, end, environment))
            return {'period': {'from': start, 'to': end}, 'metrics': {
                'events_per_day': [], 'error_rate_by_type': [], 'api_latency_per_day': []}}
        monkeypatch.setattr(report, 'build_report', build)
        monkeypatch.setattr(router, 'report_cache', report.ReportCache())
        async with AsyncClient(transport=ASGITransport(app=app), base_url='http://test') as client:
            assert (await client.get('/telemetry/report')).status_code == 401
            denied = {'Authorization': 'Bearer ' + create_access_token(uuid4(), 'direction')}
            assert (await client.get('/telemetry/report', headers=denied)).status_code == 403
            headers = {'Authorization': 'Bearer ' + create_access_token(uuid4(), 'technology')}
            invalid = ['start_date=bad', 'start_date=2026-01-01T00:00:00',
                       'start_date=2026-01-02T00:00:00Z&end_date=2026-01-01T00:00:00Z']
            for query in invalid:
                assert (await client.get('/telemetry/report?' + query, headers=headers)).status_code == 422
            query = {'start_date': '2026-01-01T01:00:00+01:00', 'end_date': '2026-01-02T00:00:00Z'}
            value = await client.get('/telemetry/report', params=query, headers=headers)
            assert value.status_code == 200
            assert set(value.json()) == {'period', 'metrics'}
            assert set(value.json()['period']) == {'from', 'to'}
            assert value.headers['cache-control'] == 'no-store'
            query['start_date'] = '2026-01-01T00:00:00Z'
            assert (await client.get('/telemetry/report', params=query, headers=headers)).json() == value.json()
            assert len(calls) == 1
            monkeypatch.setattr(router, 'get_settings', lambda: Settings(_env_file=None, app_environment='production'))
            assert (await client.get('/telemetry/report', headers=headers)).status_code == 404
    asyncio.run(run())


def test_failed_build_is_not_cached(monkeypatch):
    async def run():
        cache = report.ReportCache()
        async def fail(*args):
            raise report.StorageUnavailable('Synthetic failure')
        monkeypatch.setattr(report, 'build_report', fail)
        with pytest.raises(report.StorageUnavailable):
            await cache.get(None, None, 'test')
        assert not cache.entries
    asyncio.run(run())
