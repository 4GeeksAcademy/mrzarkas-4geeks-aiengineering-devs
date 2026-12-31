"""Random Forest selection and fixed-origin recursive forecasts."""
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from .dataset import CUT
from .features import FEATURES, feature_row, history_series, training_features


@dataclass(frozen=True)
class ModelConfig:
    n_estimators: int = 200
    max_depth: int = 3
    min_samples_leaf: int = 2
    random_state: int = 42
    n_jobs: int = 1
    max_features: float = 1.0


@dataclass
class FittedForecast:
    model: RandomForestRegressor
    config: ModelConfig
    fit_dates: pd.DatetimeIndex
    history_end: pd.Timestamp
    feature_names: tuple[str, ...] = FEATURES


def fit_model(history: pd.DataFrame, config: ModelConfig) -> FittedForecast:
    if pd.Timestamp(history["month"].max()) >= CUT:
        raise ValueError("Model fit cannot include the independent holdout")
    x, y, dates = training_features(history)
    model = RandomForestRegressor(**asdict(config))
    model.fit(x, y)
    return FittedForecast(model, config, dates.copy(), pd.Timestamp(history["month"].max()))


def recursive_forecast(fitted: FittedForecast, history: pd.DataFrame, horizon: int = 24) -> pd.DataFrame:
    if not isinstance(horizon, int) or not 1 <= horizon <= 24:
        raise ValueError("Supported horizon is one to twenty-four months")
    buffer = history_series(history)
    if buffer.index[-1] != fitted.history_end:
        raise ValueError("Forecast history must end at the fitted origin")
    rows = []
    for h in range(1, horizon + 1):
        target = buffer.index[-1] + pd.offsets.MonthBegin(1)
        prediction = float(fitted.model.predict(feature_row(buffer, target).reshape(1, -1))[0])
        if not np.isfinite(prediction) or prediction <= 0:
            raise ValueError("Model produced invalid revenue")
        rows.append((target, h, prediction))
        buffer.loc[target] = prediction
    return pd.DataFrame(rows, columns=["month", "horizon", "predicted_usd"])


def seasonal_naive(history: pd.DataFrame, horizon: int = 24) -> np.ndarray:
    if not isinstance(horizon, int) or not 1 <= horizon <= 24:
        raise ValueError("Supported horizon is one to twenty-four months")
    buffer = history_series(history)
    if buffer.index[-1] >= CUT:
        raise ValueError("Baseline origin cannot include the independent holdout")
    if len(buffer) < 12:
        raise ValueError("Baseline needs twelve observed months")
    values = buffer.tolist()
    for _ in range(horizon):
        values.append(values[-12])
    return np.array(values[-horizon:])


def backtest(train: pd.DataFrame, config: ModelConfig, origin: pd.Timestamp) -> pd.DataFrame:
    if train["month"].max() >= CUT:
        raise ValueError("Backtests may only receive development years")
    origin = pd.Timestamp(origin)
    history = train.loc[train["month"] <= origin, ["month", "revenue_usd"]].copy()
    actual = train.loc[(train["month"] > origin) & (train["month"] <= origin + pd.DateOffset(months=24))]
    if history.empty or history["month"].max() != origin or len(actual) != 24:
        raise ValueError("Backtest requires an observed origin and all twenty-four destinations")
    fitted = fit_model(history, config)
    predicted = recursive_forecast(fitted, history)
    if not predicted["month"].equals(actual["month"].reset_index(drop=True)):
        raise ValueError("Backtest destination dates do not match")
    predicted["actual_usd"] = actual["revenue_usd"].to_numpy()
    predicted["origin"] = origin
    predicted["absolute_error_usd"] = (predicted["actual_usd"] - predicted["predicted_usd"]).abs()
    return predicted


def select_model(train: pd.DataFrame) -> tuple[ModelConfig, list[dict]]:
    """Four prespecified candidates, two twenty-four-month selection paths."""
    records = []
    for depth in (3, 6):
        for leaf in (2, 4):
            config = ModelConfig(max_depth=depth, min_samples_leaf=leaf)
            folds = []
            for origin in ("2017-12-01", "2018-12-01"):
                path = backtest(train, config, pd.Timestamp(origin))
                error = path["predicted_usd"] - path["actual_usd"]
                folds.append({"origin": origin, "destination_end": str(path["month"].max().date()),
                              "horizon": 24, "fit_rows_after_warmup": len(train.loc[train["month"] <= origin]) - 12,
                              "mae_usd": float(error.abs().mean()), "rmse_usd": float(np.sqrt((error ** 2).mean()))})
            records.append({"config": asdict(config), "folds": folds,
                            "mae_usd": float(np.mean([f["mae_usd"] for f in folds])),
                            "rmse_usd": float(np.mean([f["rmse_usd"] for f in folds]))})
    best = min(records, key=lambda r: (r["mae_usd"], r["rmse_usd"], r["config"]["max_depth"], -r["config"]["min_samples_leaf"]))
    return ModelConfig(**best["config"]), records
