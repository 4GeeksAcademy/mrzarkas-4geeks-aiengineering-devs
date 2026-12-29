"""Real0023-to0024 migration: populated copy, publisher continuity and fencing."""
import asyncio
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import MetaData, Table, func, select, text
from sqlalchemy.dialects.postgresql import insert

from app.reporting.models import PipelinePublication, MonthlyPublicationState
from healthcore_business_performance.publication import context, read_publication, read_month, acquire_window, release_window
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_publication_integration import prepared, publish, repack

pytestmark = pytest.mark.integration


def migrate(engine, command, revision):
    api = Path(__file__).resolve().parents[1]
    env = dict(os.environ, DATABASE_URL=engine.url.render_as_string(hide_password=False), APP_ENVIRONMENT='test')
    code = ("from app.core.config import Settings; Settings.model_config['env_file']=None; "
            "from alembic.config import Config; from alembic import command; "
            f"c=Config({str(api/'alembic.ini')!r}); c.set_main_option('script_location',{str(api/'alembic')!r}); "
            f"command.{command}(c,{revision!r})")
    return subprocess.run([sys.executable, '-c', code], env=env, cwd=tempfile.gettempdir(),
                          capture_output=True, text=True)


async def columns(factory):
    async with factory() as session:
        return list((await session.scalars(text("SELECT column_name FROM information_schema.columns "
            "WHERE table_schema='reporting' AND table_name='monthly_clinic_supply_performance' "
            "ORDER BY ordinal_position"))).all())


EXPECTED = ['id', 'clinic_id', 'country', 'month_start', 'total_supply_cost', 'supply_consumption_count',
            'critical_stockout_count', 'expiry_risk_count', 'currency', 'computed_at']


def test_populated_migration_preserves_metrics_uuid_lineage_and_next_publication(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch, revision='0023_reporting_requests')
        try:
            request, cost = await prepared(factory, 'US', 8)
            value = await context(factory, request['run_id'])
            output, source = value['output'], value['snapshot']['reference']
            monthly_id = uuid4()
            async with factory() as session, session.begin():
                conn = await session.connection()
                legacy = await conn.run_sync(lambda sync: Table('monthly_clinic_supply_performance',
                    MetaData(), schema='reporting', autoload_with=sync, resolve_fks=False))
                at = await session.scalar(select(func.clock_timestamp()))
                # Valid prior release fixture from actual extraction/transformation,
                # inserted through reflected0023 SQL, not the normalized ORM.
                row = dict(output['rows'][0], id=monthly_id, month_start=value['month_start'],
                    total_supply_cost=Decimal(output['rows'][0]['total_supply_cost']), computed_at=at,
                    run_id=request['run_id'], calculation_version=output['reference']['calculation_version'],
                    source_manifest_hash=source['snapshot_hash'], publication_generation=1)
                await session.execute(insert(legacy).values(row))
                marker = dict(run_id=str(request['run_id']), parent_run_id=None,
                    source_instance=str(value['source_instance']), country='US', environment='test',
                    month_start=value['month_start'].isoformat(), generation=1, rows_loaded=1,
                    snapshot_at=value['snapshot_at'].isoformat(), computed_at=at.isoformat(),
                    output_hash=output['reference']['output_hash'], calculation_version=row['calculation_version'],
                    status='Completed', publication_created=True)
                session.add(PipelinePublication(run_id=request['run_id'], parent_run_id=None,
                    source_instance=value['source_instance'], country='US', environment='test',
                    month_start=value['month_start'], generation=1, rows_loaded=1,
                    snapshot_at=value['snapshot_at'], computed_at=at, output_hash=marker['output_hash'], result=marker))
                session.add(MonthlyPublicationState(country='US', month_start=value['month_start'],
                    source_instance=value['source_instance'], environment='test', generation=1,
                    current_run_id=request['run_id'], snapshot_at=value['snapshot_at'],
                    output_hash=marker['output_hash'], clinic_ids=[row['clinic_id']]))
            assert len(await columns(factory)) == 14
            assert migrate(engine, 'upgrade', 'head').returncode == 0
            assert await columns(factory) == EXPECTED
            assert await read_publication(factory, request['run_id']) == marker
            report = await read_month(factory, country='US', month_start=value['month_start'])
            assert report['publication'] == marker and Decimal(report['rows'][0]['total_supply_cost']) == cost
            assert await publish(factory, request) == marker
            next_request = await repack(factory, request)
            next_marker = await publish(factory, next_request)
            assert next_marker['generation'] == 2
            async with factory() as session:
                retained = (await session.execute(text('SELECT * FROM reporting.monthly_clinic_supply_performance_legacy'))).mappings().one()
                current_id = await session.scalar(text('SELECT id FROM reporting.monthly_clinic_supply_performance'))
                lineage = (await session.execute(text('SELECT * FROM reporting.monthly_clinic_supply_lineage'))).mappings().one()
                assert retained['id'] == current_id == monthly_id
                assert dict(retained) == row
                assert lineage['run_id'] == next_request['run_id'] and lineage['publication_generation'] == 2
            denied = migrate(engine, 'downgrade', '0023_reporting_requests')
            assert denied.returncode != 0 and 'requires empty QA tables' in denied.stderr
            assert (await read_month(factory, country='US', month_start=value['month_start']))['publication'] == next_marker
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())


def test_schema_migration_refuses_active_publisher_and_retries_after_release(monkeypatch):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch, revision='0023_reporting_requests')
        try:
            request, _ = await prepared(factory, 'UK', 8)
            lease = await acquire_window(factory, request['run_id'])
            blocked = migrate(engine, 'upgrade', 'head')
            assert blocked.returncode != 0 and 'requires no active publisher' in blocked.stderr
            assert len(await columns(factory)) == 14
            await release_window(factory, lease)
            assert migrate(engine, 'upgrade', 'head').returncode == 0
            assert await columns(factory) == EXPECTED
            completed = await publish(factory, request)
            assert completed['status'] == 'Completed'
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())
