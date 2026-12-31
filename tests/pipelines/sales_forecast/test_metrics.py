import math

import numpy as np
import pytest

from data.pipelines.sales_forecast.evaluation import (
    baseline_improvement, error_metrics, k2_score, normalized_gini, population_stability, psi_edges, psi_from_proportions,
)
from data.pipelines.sales_forecast.uncertainty import Calibration, interval_metrics, prediction_intervals


def test_tst_009_mse_independent_case():
    assert error_metrics([1, 3], [2, 1])["mse_usd_squared"] == 2.5


def test_tst_021_finance_golden_case_and_degenerate():
    result = error_metrics([1, 3], [2, 1])
    assert result["mae_usd"] == 1.5
    assert result["wape_percent"] == 75
    assert result["mape_percent"] == pytest.approx(250 / 3)
    assert result["bias_usd"] == -.5
    assert result["r_squared"] == -1.5
    assert result["rmse_usd"] == math.sqrt(2.5)
    assert baseline_improvement(1, 2) == 50
    assert baseline_improvement(0, 0) is None
    zeros = error_metrics([0, 0], [1, 1])
    assert zeros["wape_percent"] is None and zeros["r_squared"] is None and zeros["mape_percent"] is None


@pytest.mark.parametrize("y,p", [([], []), ([1], [1, 2]), ([np.nan], [1]), ([[1]], [[1]]), ([1], [np.inf])])
def test_metrics_invalid_vectors_refused(y, p):
    with pytest.raises(ValueError): error_metrics(y, p)


def test_tst_010_psi_independent_proportions():
    assert psi_from_proportions([.5, .5], [.25, .75]) == pytest.approx(.25 * math.log(3))
    assert psi_from_proportions([0, 1], [0, 1]) == 0
    assert math.isfinite(psi_from_proportions([0, 1], [1, 0]))


def test_tst_010_psi_bins_ties_and_overflow():
    edges = np.array([-np.inf, 1, np.inf])
    result = population_stability([0, 1, 2, 3], [-10, 1, 2, 100], edges)
    assert result["psi"] == 0
    assert result["reference_proportions"] == [.5, .5]
    frozen = psi_edges([1, 2, 3, 4, 5])
    population_stability([1, 2, 3], [100, 200, 300], frozen)
    np.testing.assert_allclose(frozen, [-np.inf, 1.8, 2.6, 3.4, 4.2, np.inf], rtol=1e-14, atol=1e-14)
    assert len(psi_edges([1, 1, 1])) == 2
    assert len(psi_edges([1, 1, 1, 2, 2])) < 6


@pytest.mark.parametrize("y,p", [([1, 1], [0, 1]), ([-1, 2], [1, 0])])
def test_psi_invalid_proportions(y, p):
    with pytest.raises(ValueError): psi_from_proportions(y, p)


def test_tst_011_gini_independent_rank_cases():
    assert normalized_gini([1, 2, 3], [1, 2, 3]) == 1
    assert normalized_gini([1, 2, 3], [3, 2, 1]) == pytest.approx(-1)
    assert normalized_gini([1, 2, 3], [1, 1, 1]) == 0
    assert normalized_gini([0, 0], [1, 2]) is None
    assert normalized_gini([2, 2], [1, 2]) is None
    assert normalized_gini([1, 2, 3], [3, 3, 1]) == pytest.approx(-1)
    with pytest.raises(ValueError): normalized_gini([-1, 2], [1, 2])


@pytest.mark.parametrize("actual,predicted,expected", [
    ([1, 2, 3], [1, 2, 3], 1.0),
    ([1, 2, 3], [2, 2, 2], 0.0),
    ([1, 3], [2, 1], -1.5),
    ([1, 2, 3], [3, 2, 1], -3.0),
    ([4, 4], [4, 4], None),
    ([3], [3], None),
])
def test_tst_012_k2_as_r_squared_independent_cases(actual, predicted, expected):
    # Expectations are independently calculated from SSE/SST, not from the implementation.
    value = k2_score(actual, predicted)
    if expected is None:
        assert value is None
    else:
        assert value == pytest.approx(expected)


@pytest.mark.parametrize("actual,predicted", [([], []), ([1], [1, 2]), ([np.nan], [1])])
def test_tst_012_k2_invalid_observations(actual, predicted):
    with pytest.raises(ValueError):
        k2_score(actual, predicted)


def test_tst_013_coherent_interval_limits():
    calibration = Calibration(.9, (2., 3.), (2., 3.), (13, 13), ("2020-12-01",), "2023-12-01")
    lo, hi = prediction_intervals([1, 5], calibration)
    np.testing.assert_array_equal(lo, [0, 2]); np.testing.assert_array_equal(hi, [3, 8])
    with pytest.raises(ValueError): prediction_intervals([1, np.nan], calibration)
    with pytest.raises(ValueError): interval_metrics([1], [3], [2])


def test_tst_022_interval_independent_case():
    metrics = interval_metrics([1, 3], [0, 2], [2, 2.5])
    assert metrics["coverage_percent"] == 50
    assert metrics["mean_width_usd"] == 1.25
    assert metrics["underprediction_percent"] == 50
    assert metrics["overprediction_percent"] == 0
