"""Atomic immutable metric output checkpoints; no KPI destination or publication."""
from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select, text
from sqlalchemy.dialects.postgresql import insert

from healthcore_business_performance.extraction import load_snapshot
from healthcore_business_performance.metrics import CALCULATION_VERSION, MetricsInvalid, calculate_metrics, decimal_text, output_digest
from app.reporting.models import PipelineRunOutput, PipelineTransformation
from app.telemetry.source_closure import DEPARTMENTS


class TransformationUnavailable(RuntimeError):
    """Safe storage/checkpoint error, including unknown commit acknowledgement."""


async def load_output(factory, run_id: UUID):
    """Recover verified OutputRef and rows; never trust a partial staged count."""
    try:
        snapshot = await load_snapshot(factory, run_id)
        if snapshot is None:
            return None
        async with factory() as session, session.begin():
            await session.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
            saved = await session.get(PipelineTransformation, (run_id, CALCULATION_VERSION))
            if saved is None:
                return None
            reference = snapshot['reference']
            stored = (await session.scalars(select(PipelineRunOutput).where(PipelineRunOutput.run_id == run_id,
                PipelineRunOutput.calculation_version == CALCULATION_VERSION).order_by(PipelineRunOutput.clinic_id))).all()
            rows = [dict(clinic_id=row.clinic_id, country=row.country, month_start=row.month_start.isoformat(),
                total_supply_cost=decimal_text(row.total_supply_cost), supply_consumption_count=row.supply_consumption_count,
                critical_stockout_count=row.critical_stockout_count, expiry_risk_count=row.expiry_risk_count,
                currency=row.currency) for row in stored]
            result = saved.result
            control = reference['source_control']
            expected_keys = {'run_id', 'calculation_version', 'status', 'country', 'period', 'input_hash',
                'snapshot_hash', 'output_hash', 'rows_staged', 'department_counts', 'publication_created'}
            if (set(result) != expected_keys or reference['status'] != 'Extracted' or saved.input_hash != reference['input_hash']
                or saved.snapshot_hash != reference['snapshot_hash'] or len(rows) != saved.expected_rows
                or {row['clinic_id'] for row in rows} != {row['clinic_id'] for row in control['clinics']}
                or result['output_hash'] != saved.output_hash or result['input_hash'] != saved.input_hash
                or result['snapshot_hash'] != saved.snapshot_hash or result['rows_staged'] != len(rows)
                or result['run_id'] != str(run_id) or result['calculation_version'] != CALCULATION_VERSION
                or result['country'] != reference['country'] or result['period'] != reference['period']
                or result['publication_created'] is not False
                or result['status'] != 'Transformed' or any(row['country'] != reference['country']
                    or row['month_start'] != reference['period']['from'][:10]
                    or row['currency'] != ('USD' if reference['country'] == 'US' else 'GBP') for row in rows)):
                raise TransformationUnavailable('Transformation unavailable')
            detail = result['department_counts']
            if (set(detail) != {row['clinic_id'] for row in rows} or any(
                set(detail[row['clinic_id']]) != set(DEPARTMENTS)
                or any(type(value) is not int or value < 0 for value in detail[row['clinic_id']].values())
                or sum(detail[row['clinic_id']].values()) != row['supply_consumption_count'] for row in rows)):
                raise TransformationUnavailable('Transformation unavailable')
            actual = output_digest(rows, result['department_counts'], country=reference['country'],
                month_start=reference['period']['from'][:10], catalogue_digest=control['catalogue_digest'])
            if actual != saved.output_hash:
                raise TransformationUnavailable('Transformation unavailable')
            return {'reference': result, 'rows': rows}
    except Exception:
        raise TransformationUnavailable('Transformation unavailable') from None


async def transform_business_metrics(factory, run_id: UUID, *, compute=None):
    """One (run,version) checkpoint and all clinic outputs commit together."""
    existing = await load_output(factory, run_id)
    if existing is not None:
        return existing['reference']
    try:
        snapshot = await load_snapshot(factory, run_id)
    except Exception:
        raise TransformationUnavailable('Transformation unavailable') from None
    if snapshot is None:
        raise MetricsInvalid('SNAPSHOT_MISSING')
    # Direct adapters retain the pure implementation; Prefect can supply a
    # cache-aware calculation without skipping this run's durable checkpoint.
    pack = await compute(snapshot) if compute is not None else calculate_metrics(snapshot)
    source = snapshot['reference']
    result = dict(run_id=str(run_id), calculation_version=CALCULATION_VERSION, status='Transformed',
        country=source['country'], period=source['period'], input_hash=source['input_hash'],
        snapshot_hash=source['snapshot_hash'], output_hash=pack['output_hash'], rows_staged=len(pack['rows']),
        department_counts=pack['department_counts'], publication_created=False)
    try:
        async with factory() as session, session.begin():
            won = await session.scalar(insert(PipelineTransformation).values(run_id=run_id,
                calculation_version=CALCULATION_VERSION, created_at=func.transaction_timestamp(),
                input_hash=source['input_hash'], snapshot_hash=source['snapshot_hash'], output_hash=pack['output_hash'],
                expected_rows=len(pack['rows']), result=result).on_conflict_do_nothing(
                    index_elements=[PipelineTransformation.run_id, PipelineTransformation.calculation_version])
                .returning(PipelineTransformation.run_id))
            if won is not None:
                rows = [dict(row, month_start=date.fromisoformat(row['month_start']),
                    total_supply_cost=Decimal(row['total_supply_cost']), run_id=run_id,
                    calculation_version=CALCULATION_VERSION) for row in pack['rows']]
                await session.execute(insert(PipelineRunOutput).values(rows))
    except Exception:
        raise TransformationUnavailable('Transformation unavailable') from None
    confirmed = await load_output(factory, run_id)
    if confirmed is None:
        raise TransformationUnavailable('Transformation unavailable')
    return confirmed['reference']
