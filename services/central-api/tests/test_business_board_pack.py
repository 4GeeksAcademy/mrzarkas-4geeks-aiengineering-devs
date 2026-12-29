"""Exact Markdown formatting and complete-publication operator boundary."""
import asyncio
from copy import deepcopy
from datetime import UTC, datetime
from decimal import Decimal

import pytest
from fastapi import HTTPException

from app.reporting.board_pack import prepare_board_pack, render_board_pack
from reporting_test_database import cleanup_reporting_database, fresh_reporting_database
from test_business_publication_integration import prepared, publish
from test_business_source_revisions import raw_source

# QA runner may export this verified synthetic sample after the tests.
SYNTHETIC_SAMPLE = ''


def example():
    return {'month_start':'2027-06-01','clinics':[dict(clinic_id=f'synthetic-{country.lower()}-{index}',
        country=country,currency='USD' if country=='US' else 'GBP',
        total_supply_cost=Decimal('1234567890123456789.123456'),supply_consumption_count=index+1,
        critical_stockout_count=1,expiry_risk_count=2) for country,count in [('US',9),('UK',3)]
        for index in range(count)]}


def test_twelve_clinic_pack_retains_exact_numbers_and_separate_countries():
    value=example();text=render_board_pack(value)
    assert text.count('| synthetic-')==12
    assert '## US — USD' in text and '## UK — GBP' in text
    assert text.count('1234567890123456789.123456')==12
    reverse=deepcopy(value);reverse['clinics'].reverse()
    assert render_board_pack(reverse)==text


@pytest.mark.parametrize('fault',['currency','duplicate','month','negative_cost'])
def test_pack_rejects_invalid_business_rows(fault):
    value=example()
    if fault=='currency':value['clinics'][0]['currency']='GBP'
    if fault=='duplicate':value['clinics'].append(deepcopy(value['clinics'][0]))
    if fault=='month':value['month_start']='2027-06-02'
    if fault=='negative_cost':value['clinics'][0]['total_supply_cost']=Decimal('-1')
    with pytest.raises(ValueError):render_board_pack(value)


@pytest.mark.integration
def test_operator_pack_requires_both_publications_and_preserves_sources(monkeypatch):
    async def run():
        global SYNTHETIC_SAMPLE
        engine,factory=await fresh_reporting_database(monkeypatch)
        month=datetime(2027,2,1,tzinfo=UTC)
        try:
            us,_=await prepared(factory,'US',2)
            await publish(factory,us)
            with pytest.raises(HTTPException) as error:
                await prepare_board_pack(factory,'test',month.date())
            assert error.value.status_code==503
            uk,_=await prepared(factory,'UK',2)
            await publish(factory,uk)
            before=await raw_source(factory)
            pack=await prepare_board_pack(factory,'test',month.date())
            assert 'Month: 2027-02-01' in pack and '## US — USD' in pack and '## UK — GBP' in pack
            assert pack.count(' | 21.25 | 1 | 1 | 1 |')==2
            assert await raw_source(factory)==before
            with pytest.raises(ValueError):await prepare_board_pack(factory,'production',month.date())
            SYNTHETIC_SAMPLE=pack
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())
