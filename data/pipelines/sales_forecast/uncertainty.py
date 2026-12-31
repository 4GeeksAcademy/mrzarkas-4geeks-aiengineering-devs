"""Historical residual bands; no exchangeability or guaranteed coverage claim."""
from dataclasses import dataclass
from math import ceil

import numpy as np
import pandas as pd

from .evaluation import paired
from .forecast import ModelConfig, backtest


@dataclass(frozen=True)
class Calibration:
    nominal: float
    raw_widths: tuple[float, ...]
    widths: tuple[float, ...]
    support: tuple[int, ...]
    origins: tuple[str, ...]
    last_destination: str


def calibrate(train: pd.DataFrame, config: ModelConfig, nominal: float = 0.9) -> tuple[Calibration, pd.DataFrame]:
    if nominal != 0.9:
        raise ValueError("The approved initial experiment fixes nominal coverage at ninety percent")
    origins = pd.date_range("2020-12-01", "2021-12-01", freq="MS")
    paths = pd.concat([backtest(train, config, origin) for origin in origins], ignore_index=True)
    raw, support = [], []
    for h in range(1, 25):
        errors = np.sort(paths.loc[paths["horizon"] == h, "absolute_error_usd"].to_numpy())
        support.append(len(errors))
        raw.append(float(errors[ceil(nominal * len(errors)) - 1]))
    calibration = Calibration(nominal, tuple(raw), tuple(np.maximum.accumulate(raw)), tuple(support),
                              tuple(str(o.date()) for o in origins), str(paths["month"].max().date()))
    return calibration, paths


def prediction_intervals(predicted, calibration: Calibration) -> tuple[np.ndarray, np.ndarray]:
    p = np.asarray(predicted, dtype=float)
    q = np.asarray(calibration.widths, dtype=float)
    if p.shape != q.shape or not np.isfinite(p).all() or (p <= 0).any() or not np.isfinite(q).all() or (q < 0).any():
        raise ValueError("Bands need positive finite predictions and matching nonnegative widths")
    return np.maximum(0, p - q), p + q


def interval_metrics(actual, lower, upper) -> dict:
    y, lo = paired(actual, lower)
    _, hi = paired(y, upper)
    if (lo > hi).any():
        raise ValueError("Lower interval bound exceeds upper bound")
    return {"coverage_percent": float(100 * np.mean((lo <= y) & (y <= hi))),
            "mean_width_usd": float(np.mean(hi - lo)), "underprediction_percent": float(100 * np.mean(y > hi)),
            "overprediction_percent": float(100 * np.mean(y < lo)), "observations": len(y)}
