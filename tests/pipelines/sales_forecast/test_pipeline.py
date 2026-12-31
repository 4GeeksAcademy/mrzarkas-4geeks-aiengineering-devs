import json
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from conftest import ROOT
from data.pipelines.sales_forecast.dataset import DATASET_SHA256, checksum
from data.pipelines.sales_forecast.pipeline import run_experiment


@pytest.fixture(scope="module")
def experiment(tmp_path_factory):
    with patch("socket.socket.connect", side_effect=AssertionError("Offline experiment attempted a network connection")):
        return run_experiment(ROOT, tmp_path_factory.mktemp("sales-offline"))


def test_tst_020_manifest_and_frozen_predictions(experiment):
    manifest = json.loads((experiment / "manifest.json").read_text())
    assert manifest["dataset_sha256"] == manifest["dataset_sha256_after"] == DATASET_SHA256
    assert manifest["fit_rows"] == 84 and manifest["test_rows"] == 24
    assert manifest["predictions_frozen_at"] < manifest["scored_at"]
    assert manifest["frozen_predictions_sha256"] == checksum(experiment / "predictions-frozen.csv")
    assert manifest["calibration"]["support"] == [13] * 24
    assert manifest["git_commit"] and manifest["code_sha256"] and manifest["versions"]
    frozen = pd.read_csv(experiment / "predictions-frozen.csv")
    scored = pd.read_csv(experiment / "predictions.csv")
    assert "actual_usd" not in frozen
    np.testing.assert_array_equal(frozen.predicted_usd, scored.predicted_usd)


def test_tst_023_static_figures_and_report(experiment):
    for name in ("forecast", "history", "training", "residuals", "horizon"):
        for extension in ("png", "svg"):
            assert (experiment / "figures" / f"{name}.{extension}").stat().st_size > 1000
    svg = (experiment / "figures/forecast.svg").read_text()
    assert "nominal 90%" in svg and "2024" in svg and "USD" in svg
    training_svg = (experiment / "figures/training.svg").read_text()
    assert "Training-only" in training_svg and "2016" in training_svg and "2023" in training_svg
    assert "<!-- 2024 -->" not in training_svg and "<!-- 2025 -->" not in training_svg
    report = (experiment / "SALES_FORECAST_REPORT.md").read_text()
    assert report.count("\n## ") == 16 and "K2=R²" in report


def test_tst_025_offline_scope_and_no_invented_business_threshold(experiment):
    metrics = json.loads((experiment / "metrics.json").read_text())
    manifest = json.loads((experiment / "manifest.json").read_text())
    assert metrics["k2"]["status"] == "RESOLVED_BY_USER_ASSUMPTION"
    assert metrics["k2"]["value"] == metrics["model"]["r_squared"]
    assert metrics["k2"]["baseline_value"] == metrics["baseline"]["r_squared"]
    assert manifest["metric_aliases"] == {"K2": "r_squared"}
    assert metrics["psi_regional_visits"]["status"] == "NOT_APPLICABLE"
    assert manifest["business_error_threshold"] is None and not manifest["deployment_authorized"]
    assert checksum(ROOT / "data/raw/healthcore_sales.csv") == DATASET_SHA256
    assert len(metrics["by_horizon"]) == 24 and len(metrics["horizon_groups"]) == 4


def test_outputs_cannot_target_raw():
    # Guard is checked before source loading or fitting to avoid needless execution.
    from data.pipelines.sales_forecast.pipeline import validate_output_base
    with pytest.raises(ValueError, match="Output"):
        validate_output_base(ROOT, ROOT / "data/raw")
