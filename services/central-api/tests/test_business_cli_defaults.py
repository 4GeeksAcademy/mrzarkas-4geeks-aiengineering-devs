"""Run the actual no-argument root command against the existing proven QA fixture."""
import subprocess

import pytest

from test_business_cli import test_exact_root_cli_from_installed_wheel_preserves_telemetry as exact_cli_fixture


@pytest.mark.integration
def test_configured_country_and_previous_month_work_without_arguments(monkeypatch, tmp_path):
    original=subprocess.run
    launches=[]
    def launch(command, *args, **kwargs):
        if isinstance(command,list) and len(command)>1 and command[1]=='data/pipelines/pipeline.py':
            # Reuse source setup/SQL/readonly assertions, but execute the actual
            # required command with no flags. No HTTP/SQL/result is mocked.
            command=command[:2]
            kwargs['env']=dict(kwargs['env'],BPP_COUNTRY='US')
            launches.append(command)
        return original(command,*args,**kwargs)
    monkeypatch.setattr(subprocess,'run',launch)
    exact_cli_fixture(monkeypatch,tmp_path)
    assert len(launches)==1 and len(launches[0])==2
