"""Explicit in-memory persistence double for contract tests, not SQL integration."""
import pytest


@pytest.fixture
def telemetry_rows(monkeypatch):
    from app.telemetry import storage
    rows = []

    async def committed(batch_rows):
        rows.extend(batch_rows)

    monkeypatch.setattr(storage, 'store_rows', committed)
    return rows
