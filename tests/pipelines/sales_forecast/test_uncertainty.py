import numpy as np
import pandas as pd
import pytest

from data.pipelines.sales_forecast.dataset import validate_dataset
from data.pipelines.sales_forecast.uncertainty import calibrate, prediction_intervals


def test_tst_014_calibration_never_receives_holdout(train, fast_config, synthetic):
    calibration, residuals = calibrate(train, fast_config)
    assert calibration.last_destination == "2023-12-01"
    assert residuals.month.max() < pd.Timestamp("2024-01-01")
    assert len(residuals) == 13 * 24
    assert calibration.support == (13,) * 24
    assert (np.diff(calibration.widths) >= 0).all()
    # Independently check nearest-rank: ceil(.9 * 13) = twelfth order statistic.
    errors = sorted(residuals.loc[residuals.horizon == 1, "absolute_error_usd"])
    assert calibration.raw_widths[0] == errors[11]
    with pytest.raises(ValueError, match="development"):
        calibrate(validate_dataset(synthetic), fast_config)


def test_tst_014_holdout_actuals_cannot_change_bands(train, fast_config, synthetic):
    from data.pipelines.sales_forecast.forecast import fit_model, recursive_forecast
    calibration, _ = calibrate(train, fast_config)
    prediction = recursive_forecast(fit_model(train, fast_config), train)
    original = prediction_intervals(prediction.predicted_usd, calibration)
    synthetic.loc[96:, "revenue_usd"] *= 1000
    repeated = prediction_intervals(prediction.predicted_usd, calibration)
    np.testing.assert_array_equal(original, repeated)
