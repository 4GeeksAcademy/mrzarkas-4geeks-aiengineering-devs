import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestRegressor

from data.pipelines.sales_forecast.dataset import temporal_split, validate_dataset
from data.pipelines.sales_forecast.features import FEATURES, feature_row, history_series, training_features
from data.pipelines.sales_forecast.forecast import backtest, fit_model, recursive_forecast, seasonal_naive, select_model


def test_tst_003_fit_dates_exclude_holdout(train, synthetic, fast_config):
    fitted = fit_model(train, fast_config)
    assert len(fitted.fit_dates) == 84
    assert fitted.fit_dates.max() == pd.Timestamp("2023-12-01")
    with pytest.raises(ValueError, match="holdout"):
        fit_model(validate_dataset(synthetic), fast_config)


def test_tst_004_fit_uses_exclusively_training(monkeypatch, train, fast_config):
    original = RandomForestRegressor.fit
    observed = []
    def fit_spy(self, x, y, *args, **kwargs):
        observed.append((x.copy(), y.copy()))
        return original(self, x, y, *args, **kwargs)
    monkeypatch.setattr(RandomForestRegressor, "fit", fit_spy)
    fit_model(train, fast_config)
    expected_x, expected_y, _ = training_features(train)
    np.testing.assert_array_equal(observed[0][0], expected_x)
    np.testing.assert_array_equal(observed[0][1], expected_y)
    assert len(observed) == 1


def test_tst_005_features_only_preceding_values():
    history = pd.Series(np.arange(1, 13, dtype=float), index=pd.date_range("2016-01-01", periods=12, freq="MS"))
    row = feature_row(history, pd.Timestamp("2017-01-01"))
    assert tuple(row[4:]) == (12, 1, 11, 6.5)
    with pytest.raises(ValueError, match="next month"):
        feature_row(history, pd.Timestamp("2016-12-01"))


def test_tst_005_training_future_perturbation(train):
    original, _, _ = training_features(train)
    changed = train.copy(); changed.loc[60:, "revenue_usd"] *= 10
    mutated, _, _ = training_features(changed)
    np.testing.assert_array_equal(original[:49], mutated[:49])


def test_tst_006_target_and_contemporaneous_variables_excluded(train):
    original, _, _ = training_features(train)
    train = train.copy(); train["visits_count"] = 999999; train["avg_revenue_per_visit_usd"] = 0
    actual, _, _ = training_features(train)
    np.testing.assert_array_equal(actual, original)
    assert "revenue_usd" not in FEATURES
    assert "visits_count" not in FEATURES and "avg_revenue_per_visit_usd" not in FEATURES


def test_tst_007_prediction_reproducible(train, fast_config):
    first = recursive_forecast(fit_model(train, fast_config), train)
    second = recursive_forecast(fit_model(train, fast_config), train)
    np.testing.assert_allclose(first.predicted_usd, second.predicted_usd, rtol=1e-10, atol=1e-8)


def test_tst_008_warmup_and_bad_history(train):
    x, y, dates = training_features(train)
    assert x.shape == (84, 8) and len(y) == 84
    assert dates[0] == pd.Timestamp("2017-01-01")
    with pytest.raises(ValueError, match="Insufficient"):
        training_features(train.iloc[:12])
    with pytest.raises(ValueError, match="consecutive"):
        history_series(train.drop(index=3))


def test_tst_016_fixed_origin_never_uses_holdout(synthetic, fast_config):
    frame = validate_dataset(synthetic)
    train, test = temporal_split(frame)
    predicted = recursive_forecast(fit_model(train, fast_config), train)
    frame.loc[frame.month >= "2024-01-01", "revenue_usd"] *= 100
    train_after, _ = temporal_split(frame)
    repeated = recursive_forecast(fit_model(train_after, fast_config), train_after)
    np.testing.assert_array_equal(predicted.predicted_usd, repeated.predicted_usd)
    assert len(predicted) == len(test) == 24
    assert predicted.month.iloc[-1] == pd.Timestamp("2025-12-01")


def test_tst_016_second_year_lag_uses_predictions(train):
    from data.pipelines.sales_forecast.forecast import FittedForecast, ModelConfig
    class LagPredictor:
        def predict(self, x): return x[:, 5] + 10
    fitted = FittedForecast(LagPredictor(), ModelConfig(), pd.DatetimeIndex([]), train.month.iloc[-1])
    forecast = recursive_forecast(fitted, train)
    np.testing.assert_allclose(forecast.predicted_usd[:12], train.revenue_usd.iloc[-12:].to_numpy() + 10)
    np.testing.assert_allclose(forecast.predicted_usd[12:], forecast.predicted_usd[:12].to_numpy() + 10)


def test_tst_018_internal_backtest_has_24_months(train, fast_config):
    path = backtest(train, fast_config, pd.Timestamp("2018-12-01"))
    assert len(path) == 24
    assert path.month.max() == pd.Timestamp("2020-12-01")
    with pytest.raises(ValueError, match="destinations"):
        backtest(train, fast_config, pd.Timestamp("2022-12-01"))


def test_tst_018_selection_receives_no_holdout(monkeypatch, train):
    import data.pipelines.sales_forecast.forecast as module
    observed = []
    def fake_backtest(data, config, origin):
        observed.append((data.month.max(), origin))
        return pd.DataFrame({"predicted_usd": [config.max_depth] * 24, "actual_usd": [3] * 24,
                             "month": pd.date_range(origin + pd.offsets.MonthBegin(1), periods=24, freq="MS")})
    monkeypatch.setattr(module, "backtest", fake_backtest)
    config, results = select_model(train)
    assert len(results) == 4 and len(observed) == 8
    assert config.max_depth == 3 and config.min_samples_leaf == 4
    assert {o for _, o in observed} == {pd.Timestamp("2017-12-01"), pd.Timestamp("2018-12-01")}
    assert all(end < pd.Timestamp("2024-01-01") for end, _ in observed)


def test_tst_019_baseline_second_year_repeats_first(train):
    predicted = seasonal_naive(train)
    np.testing.assert_array_equal(predicted[:12], train.revenue_usd.iloc[-12:])
    np.testing.assert_array_equal(predicted[12:], predicted[:12])


def test_tst_019_baseline_refuses_actual_holdout(synthetic):
    with pytest.raises(ValueError, match="holdout"):
        seasonal_naive(validate_dataset(synthetic))
