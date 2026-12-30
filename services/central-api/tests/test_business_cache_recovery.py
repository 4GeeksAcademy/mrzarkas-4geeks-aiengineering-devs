"""Expired, corrupt and missing persisted results cannot replace valid business output."""
import asyncio
import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest

from healthcore_business_performance import cli, clock, jobs
from healthcore_business_performance.computation_cache import cache_key_fn, input_identity
from healthcore_business_performance.extraction import load_snapshot
from healthcore_business_performance.observability import read_diagnostics
from healthcore_business_performance.transformation import load_output
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_publication_integration import prepared
from test_business_subflows import local_test


@pytest.mark.integration
@pytest.mark.parametrize('damage', ['expired', 'corrupt', 'missing'])
def test_persisted_result_recovery(monkeypatch, tmp_path, damage):
    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            request, _ = await prepared(factory,'US',2)
            await jobs.register_control(factory,request['control'])
            monkeypatch.setattr(clock,'now',lambda:datetime(2027,3,1,tzinfo=UTC))
            code, first = await cli.run(factory,'test','US',month_start=date(2027,2,1),key='before-damage')
            assert code == 0
            first_id=UUID(first['run_id'])
            snapshot=await load_snapshot(factory,first_id)
            key=cache_key_fn(None,{'identity':input_identity(snapshot)})
            index=tmp_path/'test/US/keys'/key
            metadata=json.loads(index.read_text())
            result_path=Path(metadata['storage_key'])
            assert result_path.is_relative_to(tmp_path/'test/US/results')
            if damage=='expired':
                metadata['expiration']=(datetime.now(UTC)-timedelta(seconds=1)).isoformat()
                index.write_text(json.dumps(metadata))
            elif damage=='corrupt':
                stored=json.loads(result_path.read_text());stored['output_hash']='corrupt'
                result_path.write_text(json.dumps(stored))
            else:
                result_path.rename(result_path.with_suffix('.preserved'))
            code, second=await cli.run(factory,'test','US',month_start=date(2027,2,1),key='after-damage')
            assert code==0
            second_id=UUID(second['run_id'])
            assert (await load_output(factory,first_id))['rows']==(await load_output(factory,second_id))['rows']
            detail=next(row for row in await read_diagnostics(factory,second_id,environment='test',country='US')
                        if row['task_name']=='calculate-business-metrics')
            assert detail['cache_hit'] is False
            if damage != 'expired':
                assert detail['error_code']=='CACHE_RECOMPUTED'
        finally:
            await cleanup_reporting_database(engine)
    monkeypatch.setenv('BPP_CACHE_DIRECTORY',str(tmp_path))
    local_test(run)
