"""Offline synthetic fixtures; no app, private environment or database fixtures."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))


@pytest.fixture
def synthetic():
    dates = pd.date_range("2016-01-01", "2025-12-01", freq="MS")
    revenue = 1000 + np.arange(120) * 5 + 100 * np.sin(2 * np.pi * dates.month / 12)
    return pd.DataFrame({"month": dates.strftime("%Y-%m-%d"), "revenue_usd": revenue,
                         "visits_count": np.full(120, 10), "avg_revenue_per_visit_usd": revenue / 10,
                         "region": "consolidated"})


@pytest.fixture
def train(synthetic):
    from data.pipelines.sales_forecast.dataset import temporal_split, validate_dataset
    return temporal_split(validate_dataset(synthetic))[0]


@pytest.fixture
def fast_config():
    from data.pipelines.sales_forecast.forecast import ModelConfig
    return ModelConfig(n_estimators=8, max_depth=3)
