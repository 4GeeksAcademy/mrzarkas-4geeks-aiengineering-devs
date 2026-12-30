"""A source cap is a permanent failure, never an implicit partial extraction."""
import asyncio
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.reporting.models import PipelineRun
from healthcore_business_performance.extraction import ExtractionUnavailable, extract_business_events
from healthcore_business_performance.publication import read_publication
from reporting_test_database import fresh_reporting_database, cleanup_reporting_database
from test_business_publication_integration import prepared, publish


@pytest.mark.integration
def test_exceeding_read_bound_creates_no_partial_checkpoint_or_publication(monkeypatch):
    async def run():
        engine, factory=await fresh_reporting_database(monkeypatch)
        try:
            request,_=await prepared(factory,'US',2)
            prior=await publish(factory,request)
            new=dict(request,run_id=uuid4())
            monkeypatch.setenv('BPP_MAX_SOURCE_ROWS','1')
            with pytest.raises(ExtractionUnavailable):
                await extract_business_events(factory,**new)
            async with factory() as session:
                assert await session.scalar(select(PipelineRun).where(PipelineRun.run_id==new['run_id'])) is None
            assert await read_publication(factory,new['run_id']) is None
            assert await read_publication(factory,request['run_id'])==prior
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())
