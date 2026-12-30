"""New source facts in the same month invalidate cached business totals immediately."""
import asyncio
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import UUID

import pytest

from healthcore_business_performance import cli, clock, jobs
from healthcore_business_performance.computation_cache import cache_key_fn, input_identity
from healthcore_business_performance.extraction import load_snapshot
from healthcore_business_performance.observability import read_diagnostics
from healthcore_business_performance.transformation import load_output
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_extraction_integration import source
from test_business_publication_integration import prepared
from test_business_subflows import local_test


@pytest.mark.integration
def test_same_window_new_content_is_a_miss_without_waiting_for_expiration(monkeypatch, tmp_path):
    async def run():
        engine, factory=await fresh_reporting_database(monkeypatch)
        try:
            request,_=await prepared(factory,'US',2)
            await jobs.register_control(factory,request['control'])
            monkeypatch.setattr(clock,'now',lambda:datetime(2027,3,1,tzinfo=UTC))
            code, first=await cli.run(factory,'test','US',month_start=date(2027,2,1),key='before-new-source')
            assert code==0
            await source(factory,'US',request['month_start'])
            control=request['control'].model_copy(update={'clinics':tuple(
                row.model_copy(update={'expected':(2,2,2,2)}) for row in request['control'].clinics)})
            await jobs.register_control(factory,control)
            code, second=await cli.run(factory,'test','US',month_start=date(2027,2,1),key='after-new-source')
            assert code==0
            first_id, second_id=UUID(first['run_id']),UUID(second['run_id'])
            a,b=await load_snapshot(factory,first_id),await load_snapshot(factory,second_id)
            assert cache_key_fn(None,{'identity':input_identity(a)}) != cache_key_fn(None,{'identity':input_identity(b)})
            rows=(await load_output(factory,second_id))['rows']
            assert Decimal(rows[0]['total_supply_cost'])==Decimal('42.50')
            assert (rows[0]['supply_consumption_count'],rows[0]['critical_stockout_count'],rows[0]['expiry_risk_count'])==(2,2,2)
            result=next(row for row in await read_diagnostics(factory,second_id,environment='test',country='US')
                        if row['task_name']=='calculate-business-metrics')
            assert result['cache_hit'] is False
        finally:
            await cleanup_reporting_database(engine)
    monkeypatch.setenv('BPP_CACHE_DIRECTORY',str(tmp_path))
    local_test(run)
