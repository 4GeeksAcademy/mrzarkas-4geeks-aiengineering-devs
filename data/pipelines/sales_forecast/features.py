"""Calendar and past-only features shared by fit and recursive forecasting."""
import numpy as np
import pandas as pd

FEATURES = ("month_sin", "month_cos", "quarter", "month_index", "lag_1", "lag_12", "mean_3", "mean_12")
WARMUP = 12


def history_series(frame: pd.DataFrame) -> pd.Series:
    dates = pd.DatetimeIndex(frame["month"])
    values = frame["revenue_usd"].to_numpy(dtype=float)
    if dates.empty or not dates.equals(pd.date_range(dates[0], dates[-1], freq="MS")):
        raise ValueError("History must contain consecutive unique month starts")
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Historical revenue must be finite and positive")
    return pd.Series(values.copy(), index=dates, name="revenue_usd")


def feature_row(history: pd.Series, target: pd.Timestamp) -> np.ndarray:
    """No target-time revenue is accepted; only the preceding history buffer."""
    target = pd.Timestamp(target)
    if len(history) < WARMUP or target != history.index[-1] + pd.offsets.MonthBegin(1):
        raise ValueError("Prediction needs twelve past months and the next month")
    if not history.index.equals(pd.date_range(history.index[0], history.index[-1], freq="MS")):
        raise ValueError("History buffer is not chronological and complete")
    values = history.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Invalid history buffer")
    angle = 2 * np.pi * target.month / 12
    return np.array([
        np.sin(angle), np.cos(angle), (target.month - 1) // 3 + 1,
        (target.year - 2016) * 12 + target.month - 1,
        values[-1], values[-12], values[-3:].mean(), values[-12:].mean(),
    ], dtype=float)


def training_features(frame: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, pd.DatetimeIndex]:
    series = history_series(frame)
    if len(series) <= WARMUP:
        raise ValueError("Insufficient history after twelve-month warm-up")
    dates = series.index[WARMUP:]
    x = np.vstack([feature_row(series.iloc[:i], series.index[i]) for i in range(WARMUP, len(series))])
    return x, series.iloc[WARMUP:].to_numpy(copy=True), dates
