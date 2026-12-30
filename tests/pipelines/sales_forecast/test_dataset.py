import numpy as np
import pandas as pd
import pytest

from data.pipelines.sales_forecast.dataset import (
    CUT, DATASET_SHA256, DatasetError, checksum, load_dataset, temporal_split, training_summary, validate_dataset,
)
from conftest import ROOT


def test_tst_001_split_exact_years(synthetic):
    frame = validate_dataset(synthetic.sample(frac=1, random_state=1))
    train, test = temporal_split(frame)
    assert len(train) == 96 and len(test) == 24
    assert set(train.month.dt.year) == set(range(2016, 2024))
    assert set(test.month.dt.year) == {2024, 2025}


def test_tst_002_no_temporal_overlap(synthetic):
    train, test = temporal_split(validate_dataset(synthetic))
    assert set(train.month).isdisjoint(test.month)
    assert train.month.max() < test.month.min() == CUT


def test_tst_015_original_immutable(tmp_path):
    source = ROOT / "data/raw/healthcore_sales.csv"
    before = source.read_bytes()
    frame, digest = load_dataset(source)
    train, test = temporal_split(frame)
    train.loc[:, "revenue_usd"] = 1
    test.to_csv(tmp_path / "derived.csv", index=False)
    assert source.read_bytes() == before
    assert checksum(source) == digest == DATASET_SHA256


@pytest.mark.parametrize("column,value", [
    ("month", None), ("revenue_usd", np.nan), ("visits_count", None),
    ("avg_revenue_per_visit_usd", np.nan), ("region", None),
])
def test_tst_008_source_nulls_rejected(synthetic, column, value):
    synthetic.loc[50, column] = value
    with pytest.raises(DatasetError, match="Missing"):
        validate_dataset(synthetic)


@pytest.mark.parametrize("kind", ["duplicate", "gap", "bad_date", "day", "infinite", "fractional_visits", "region", "schema", "negative"])
def test_tst_017_contract_rejects_invalid_source(synthetic, kind):
    if kind == "duplicate": synthetic.loc[1, "month"] = synthetic.loc[0, "month"]
    elif kind == "gap": synthetic = synthetic.drop(index=3)
    elif kind == "bad_date": synthetic.loc[0, "month"] = "2016-99-01"
    elif kind == "day": synthetic.loc[0, "month"] = "2016-01-02"
    elif kind == "infinite": synthetic.loc[0, "revenue_usd"] = np.inf
    elif kind == "fractional_visits": synthetic["visits_count"] = synthetic["visits_count"].astype(float); synthetic.loc[0, "visits_count"] = 1.2
    elif kind == "region": synthetic.loc[0, "region"] = "us"
    elif kind == "schema": synthetic = synthetic.assign(unexpected=1)
    elif kind == "negative": synthetic.loc[0, "revenue_usd"] = -1
    with pytest.raises(DatasetError):
        validate_dataset(synthetic)


def test_tst_018_eda_rejects_holdout_and_retains_extremes(train, synthetic):
    summary = training_summary(train)
    assert summary["rows"] == 96
    assert summary["period"][1] == "2023-12-01"
    assert len(summary["annual_mean_usd"]) == 8
    assert len(summary["monthly_mean_usd"]) == 12
    with pytest.raises(DatasetError, match="holdout"):
        training_summary(validate_dataset(synthetic))


def test_checksum_substitute_refused(tmp_path):
    substitute = tmp_path / "substitute.csv"
    substitute.write_text("month,revenue_usd\n2016-01-01,10\n")
    with pytest.raises(DatasetError, match="checksum"):
        load_dataset(substitute)
