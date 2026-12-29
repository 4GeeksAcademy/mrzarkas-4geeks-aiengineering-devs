"""Durable output staging and transaction faults against isolated PostgreSQL."""
import asyncio
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from healthcore_business_performance.extraction import extract_business_events, load_snapshot
from healthcore_business_performance.metrics import CALCULATION_VERSION, MetricsInvalid
from app.reporting.models import PipelineRun, PipelineRunOutput, PipelineTransformation
from healthcore_business_performance.transformation import TransformationUnavailable, load_output, transform_business_metrics
from test_business_extraction_integration import params, source
from test_telemetry_storage_integration import connection

pytestmark = pytest.mark.integration


@pytest.mark.parametrize('region', ['US', 'UK'])
def test_metrics_staging_concurrency_retry_and_restart_preserve_extraction(monkeypatch, region):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        request = params(region, datetime(2027, 3, 1, tzinfo=UTC))
        try:
            await source(factory, region, request['month_start'])
            extracted = await extract_business_events(factory, **request)
            first, concurrent = await asyncio.gather(transform_business_metrics(factory, request['run_id']),
                                                       transform_business_metrics(factory, request['run_id']))
            assert first == concurrent and first['status'] == 'Transformed' and first['rows_staged'] == 1
            assert first['publication_created'] is False
            output = await load_output(factory, request['run_id'])
            row = output['rows'][0]
            assert row['total_supply_cost'] == '21.25'
            assert (row['supply_consumption_count'], row['critical_stockout_count'], row['expiry_risk_count']) == (1, 1, 1)
            assert row['currency'] == ('USD' if region == 'US' else 'GBP')
            assert (await load_snapshot(factory, request['run_id']))['reference'] == extracted
            await engine.dispose()
            assert await load_output(factory, request['run_id']) == output
            assert await transform_business_metrics(factory, request['run_id']) == first
            async with factory() as session:
                assert (await session.get(PipelineRun, request['run_id'])).status == 'Extracted'
                rows = (await session.scalars(select(PipelineRunOutput).where(PipelineRunOutput.run_id == request['run_id']))).all()
                assert len(rows) == 1
            next_request = dict(request, run_id=uuid4())
            await extract_business_events(factory, **next_request)
            new = await transform_business_metrics(factory, next_request['run_id'])
            assert new['output_hash'] == first['output_hash']
        finally:
            await engine.dispose()
    asyncio.run(run())


@pytest.mark.parametrize('fault', ['rollback', 'lost_ack'])
def test_atomic_outputs_and_ambiguous_commit_recovery(monkeypatch, fault):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        request = params('US' if fault == 'rollback' else 'UK', datetime(2027, 5, 1, tzinfo=UTC))
        class FaultySession(AsyncSession):
            async def execute(self, statement, *args, **kwargs):
                result = await super().execute(statement, *args, **kwargs)
                if getattr(statement, 'is_insert', False) and statement.table.name == 'pipeline_run_outputs':
                    if fault == 'rollback':
                        raise RuntimeError('Synthetic private failure after output INSERT')
                    self.info['lost_ack'] = True
                return result

            @asynccontextmanager
            async def begin(self):
                async with super().begin() as transaction:
                    yield transaction
                if self.info.get('lost_ack'):
                    raise RuntimeError('Synthetic private lost ACK after real commit')
        faulty = async_sessionmaker(engine, class_=FaultySession, expire_on_commit=False)
        try:
            await source(factory, request['country'], request['month_start'])
            await extract_business_events(factory, **request)
            with pytest.raises(TransformationUnavailable) as error:
                await transform_business_metrics(faulty, request['run_id'])
            assert str(error.value) == 'Transformation unavailable'
            persisted = await load_output(factory, request['run_id'])
            assert (persisted is None) == (fault == 'rollback')
            result = await transform_business_metrics(factory, request['run_id'])
            assert result['status'] == 'Transformed'
            assert await transform_business_metrics(factory, request['run_id']) == result
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_incomplete_input_cannot_transform_or_stage_outputs(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        request = params('US', datetime(2027, 12, 1, tzinfo=UTC))
        try:
            await source(factory, 'US', request['month_start'], delivered=False)
            assert (await extract_business_events(factory, **request))['status'] == 'Incomplete'
            with pytest.raises(MetricsInvalid, match='SNAPSHOT_NOT_READY'):
                await transform_business_metrics(factory, request['run_id'])
            assert await load_output(factory, request['run_id']) is None
            async with factory() as session:
                assert await session.get(PipelineTransformation, (request['run_id'], CALCULATION_VERSION)) is None
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_output_hash_corruption_is_rejected(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        request = params('UK', datetime(2027, 6, 1, tzinfo=UTC))
        try:
            await source(factory, 'UK', request['month_start'])
            await extract_business_events(factory, **request)
            await transform_business_metrics(factory, request['run_id'])
            async with factory() as session, session.begin():
                row = await session.scalar(select(PipelineRunOutput).where(PipelineRunOutput.run_id == request['run_id']))
                row.total_supply_cost += 1  # only disposable output QA; no business source update
            with pytest.raises(TransformationUnavailable, match='Transformation unavailable'):
                await load_output(factory, request['run_id'])
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_verified_zero_month_stages_an_explicit_zero_row(monkeypatch):
    async def run():
        engine, factory, _ = connection(monkeypatch)
        request = params('UK', datetime(2027, 7, 1, tzinfo=UTC), (0, 0, 0, 0))
        try:
            assert (await extract_business_events(factory, **request))['status'] == 'Extracted'
            assert (await transform_business_metrics(factory, request['run_id']))['status'] == 'Transformed'
            row = (await load_output(factory, request['run_id']))['rows'][0]
            assert row['total_supply_cost'] == '0' and row['supply_consumption_count'] == row['critical_stockout_count'] == row['expiry_risk_count'] == 0
        finally:
            await engine.dispose()
    asyncio.run(run())


def test_postgres_integer_output_boundary_rejects_overflow_without_partial_update(monkeypatch):
    async def run():
        from decimal import Decimal
        from sqlalchemy.dialects.postgresql import insert
        from sqlalchemy.exc import SQLAlchemyError
        engine, factory, _ = connection(monkeypatch)
        request = params('UK', datetime(2027, 4, 1, tzinfo=UTC), (0, 0, 0, 0))
        try:
            await extract_business_events(factory, **request)
            await transform_business_metrics(factory, request['run_id'])
            original = await load_output(factory, request['run_id'])
            with pytest.raises(SQLAlchemyError):
                async with factory() as session, session.begin():
                    await session.execute(insert(PipelineRunOutput).values(run_id=request['run_id'],
                        calculation_version=CALCULATION_VERSION, clinic_id=original['rows'][0]['clinic_id'],
                        month_start=request['month_start'].date(), country='UK', currency='GBP',
                        total_supply_cost=Decimal(0), supply_consumption_count=2**31,
                        critical_stockout_count=0, expiry_risk_count=0))
            assert await load_output(factory, request['run_id']) == original
        finally:
            await engine.dispose()
    asyncio.run(run())
