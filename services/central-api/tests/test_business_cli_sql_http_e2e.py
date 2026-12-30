"""One real root-command -> SQL -> authenticated HTTP publication chain."""
import asyncio
import json
import os
import subprocess
import sys
import sysconfig
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from app.main import app
from app.reference_data import seed
from app.reporting.models import MonthlyClinicSupplyPerformance, PipelineRun, ReportingRequest
from app.telemetry.models import TelemetryRecord
from healthcore_business_performance import jobs
from healthcore_business_performance.publication import read_publication
from reporting_test_database import cleanup_reporting_database, fresh_reporting_database
from test_business_extraction_integration import source
from test_business_reporting_api_integration import credentials
from test_source_closure_integration import control


@pytest.mark.integration
@pytest.mark.parametrize('clock_profile', ['reference_2027','real_clock'])
def test_root_cli_sql_http_one_publication(monkeypatch, tmp_path, clock_profile):
    """No precomputed checkpoints; both countries are computed by the root CLI."""
    root = Path(__file__).resolve().parents[3]
    runtime = Path(sysconfig.get_path('purelib'))
    assert (runtime/'healthcore_business_performance/cli.py').exists()
    qa = tmp_path/'clock'
    qa.mkdir()
    customization = "from app.core.config import Settings\nSettings.model_config['env_file']=None\n"
    if clock_profile == 'reference_2027':
        customization += ("from datetime import UTC, datetime\n"
            "from healthcore_business_performance import clock\n"
            "clock.now=lambda:datetime(2027,3,1,tzinfo=UTC)\n")
        month = datetime(2027,2,1,tzinfo=UTC)
    else:
        # No product clock replacement: exercise the actual previous UTC month.
        month = (datetime.now(UTC).replace(day=1,hour=0,minute=0,second=0,microsecond=0)
                 - timedelta(days=1)).replace(day=1)
    (qa/'sitecustomize.py').write_text(customization)

    async def run():
        engine, factory = await fresh_reporting_database(monkeypatch)
        try:
            expected = {}
            for country, clinic in [('US',seed.US_CLINIC), ('UK',seed.UK_CLINIC)]:
                await source(factory,country,month)
                attestation = control(country,month,(1,1,1,1)).model_copy(update={'instance_id':uuid4()})
                await jobs.register_control(factory,attestation)
                expected[str(clinic)] = dict(clinic_id=str(clinic),country=country,
                    total_supply_cost=Decimal('21.25'),supply_consumption_count=1,
                    critical_stockout_count=1,expiry_risk_count=1,
                    currency='USD' if country=='US' else 'GBP')
            query = select(TelemetryRecord.id,TelemetryRecord.timestamp,
                TelemetryRecord.event_type,TelemetryRecord.tags).order_by(TelemetryRecord.id)
            async with factory() as session:
                before = (await session.execute(query)).all()
                assert (await session.scalars(select(PipelineRun))).all() == []

            runs = []
            for country in ('US','UK'):
                env = dict(os.environ,PYTHONPATH=os.pathsep.join((str(qa),str(runtime))),
                    DATABASE_URL=engine.url.render_as_string(hide_password=False),
                    BPP_COUNTRY=country,BPP_CACHE_DIRECTORY=str(tmp_path/'cache'),
                    PREFECT_HOME=str(tmp_path/('prefect-'+country)),PREFECT_API_URL='',PREFECT_API_KEY='',
                    PREFECT_SERVER_ANALYTICS_ENABLED='false',PREFECT_LOGGING_TO_API_ENABLED='false',
                    PREFECT_RESULTS_PERSIST_BY_DEFAULT='false',TELEMETRY_ENABLED='false')
                # Required command, without flags; only trusted regional environment.
                result = await asyncio.to_thread(subprocess.run,
                    [sys.executable,'data/pipelines/pipeline.py'],cwd=root,env=env,
                    capture_output=True,text=True,timeout=120)
                assert result.returncode == 0, 'Root CLI did not confirm the expected publication'
                value = json.loads(result.stdout.strip().splitlines()[-1])
                assert value['status']=='Completed' and value['records_processed']==4 and value['records_loaded']==1
                runs.append(UUID(value['run_id']))
                marker = await read_publication(factory,runs[-1])
                assert marker['country']==country and marker['month_start']==month.date().isoformat()

            async with factory() as session:
                sql = (await session.scalars(select(MonthlyClinicSupplyPerformance))).all()
                assert len(sql)==2
                for row in sql:
                    observed = {name:getattr(row,name) for name in expected[str(row.clinic_id)]}
                    assert observed==expected[str(row.clinic_id)] and row.month_start==month.date()
                for run_id in runs:
                    row = await session.get(ReportingRequest,run_id)
                    assert row.status=='Completed' and row.records_loaded==1
                    assert (await session.get(PipelineRun,run_id)).records_processed==4

            async with AsyncClient(transport=ASGITransport(app=app),base_url='http://test') as client:
                headers = await credentials(factory,'direction')
                response = await client.get('/reporting/monthly-clinic-supply-performance',headers=headers)
                assert response.status_code==200 and 'no-store' in response.headers['cache-control']
                report = json.loads(response.text,parse_float=Decimal)
                assert set(report)=={'month_start','clinics'} and report['month_start']==month.date().isoformat()
                assert {row['clinic_id']:row for row in report['clinics']}==expected
                for run_id in runs:
                    response = await client.get('/reporting/pipeline-runs/'+str(run_id),headers=headers)
                    assert response.status_code==200 and response.json()['status']=='Completed'
                    assert response.json()['records_processed']==4 and response.json()['records_loaded']==1
            async with factory() as session:
                assert (await session.execute(query)).all()==before
        finally:
            await cleanup_reporting_database(engine)
    asyncio.run(run())
