"""Manual UTC months preserve default source policy and all completeness guards."""
import asyncio
from datetime import UTC, date, datetime

import pytest

from app.reporting.schemas import RunRequest
from app.telemetry.source_closure import CALENDAR, UTC_MONTHS, _snapshot, month_bounds
from healthcore_business_performance import clock, requests
from reporting_test_database import cleanup_reporting_database, fresh_reporting_database
from test_business_extraction_integration import source
from test_business_source_revisions import raw_source
from test_source_closure_integration import control


def test_unknown_calendar_policy_is_rejected_before_source_access():
    start,end=month_bounds(datetime(2026,2,1,tzinfo=UTC))
    with pytest.raises(ValueError,match='UNKNOWN_SOURCE_CALENDAR_POLICY'):
        asyncio.run(_snapshot(None,'test','US',start,end,None,end,calendar_policy='unapproved'))


def test_manual_request_calendar_keeps_closed_month_and_backfill_guards(monkeypatch):
    monkeypatch.setattr(clock,'now',lambda:datetime(2026,12,30,tzinfo=UTC))
    requests.validate_run(RunRequest(month_start=date(2026,11,1),country='US'))
    for month in [date(2026,12,1),date(2027,1,1),date(2026,9,1)]:
        with pytest.raises(requests.PipelineRequestError):
            requests.validate_run(RunRequest(month_start=month,country='US'))
    requests.validate_run(RunRequest(month_start=date(2026,9,1),country='US',mode='backfill'))


@pytest.mark.integration
@pytest.mark.parametrize('year',[2026,2028])
def test_new_calendar_requires_explicit_policy_and_complete_unchanged_sources(monkeypatch, year):
    async def run():
        engine,factory=await fresh_reporting_database(monkeypatch)
        try:
            start,end=month_bounds(datetime(year,2,1,tzinfo=UTC))
            await source(factory,'US',start)
            attestation=control('US',start,(1,1,1,1))
            before=await raw_source(factory)
            old_inputs=[]
            old,_=await _snapshot(factory,'test','US',start,end,attestation,end,extracted=old_inputs)
            assert old['calendar_version']==CALENDAR and old['status']=='Incomplete'
            assert 'CALENDAR_YEAR_UNAVAILABLE' in old['reasons'] and old_inputs==[]
            inputs=[]
            new,_=await _snapshot(factory,'test','US',start,end,attestation,end,
                extracted=inputs,calendar_policy=UTC_MONTHS)
            assert new['calendar_version']==UTC_MONTHS and new['status']=='Complete' and len(inputs)==4
            assert new['input_hash']!=old['input_hash'] and new['reasons']==[]
            for evidence,now,reason in [(None,end,'SOURCE_CONTROL_MISSING'),
                    (attestation,start,'PERIOD_NOT_CLOSED'),
                    (attestation.model_copy(update={'clinics':tuple(row.model_copy(update={'intervals':()})
                        for row in attestation.clinics)}),end,'COVERAGE_GAP')]:
                rows=[]
                value,_=await _snapshot(factory,'test','US',start,end,evidence,now,
                    extracted=rows,calendar_policy=UTC_MONTHS)
                assert value['status']=='Incomplete' and reason in value['reasons'] and rows==[]
            assert await raw_source(factory)==before
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())
