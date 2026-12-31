"""Immutable source loading and explicit calendar contracts."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd

DATASET_SHA256 = "bb4dd5128049d7efdaccac4c3cd1d166b2e1fe56bcaca0bd9a4084b01345be7c"
COLUMNS = ("month", "revenue_usd", "visits_count", "avg_revenue_per_visit_usd", "region")
NUMERIC = COLUMNS[1:4]
CUT = pd.Timestamp("2024-01-01")


class DatasetError(ValueError):
    """Source does not satisfy the documented data contract."""


def checksum(path: Path) -> str:
    return sha256(Path(path).read_bytes()).hexdigest()


def validate_dataset(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate the exact supplied schema; return a sorted independent copy."""
    if tuple(frame.columns) != COLUMNS:
        raise DatasetError("Expected the five documented columns in source order")
    result = frame.copy(deep=True)
    if result.isna().any().any():
        raise DatasetError("Missing source values cannot be silently imputed")
    if not result["month"].astype(str).str.fullmatch(r"\d{4}-\d{2}-01").all():
        raise DatasetError("Dates must be YYYY-MM-01")
    try:
        result["month"] = pd.to_datetime(result["month"], format="%Y-%m-%d", errors="raise")
        for name in NUMERIC:
            result[name] = pd.to_numeric(result[name], errors="raise")
    except (ValueError, TypeError) as exc:
        raise DatasetError("Invalid date or numeric type") from exc
    if not np.isfinite(result[list(NUMERIC)].to_numpy(dtype=float)).all():
        raise DatasetError("Numeric values must be finite")
    if (result[list(NUMERIC)] <= 0).any().any():
        raise DatasetError("The supplied monthly contract requires positive values")
    visits = result["visits_count"].to_numpy(dtype=float)
    if not np.equal(visits, np.floor(visits)).all():
        raise DatasetError("visits_count must be integral")
    result["visits_count"] = result["visits_count"].astype("int64")
    if not result["region"].eq("consolidated").all():
        raise DatasetError("The supplied dataset contains only consolidated rows")
    if result.duplicated(["month", "region"]).any():
        raise DatasetError("Duplicate monthly key")
    result = result.sort_values("month", kind="stable").reset_index(drop=True)
    expected = pd.date_range("2016-01-01", "2025-12-01", freq="MS")
    if not pd.DatetimeIndex(result["month"]).equals(expected):
        raise DatasetError("Expected exactly 120 complete months, 2016 through 2025")
    return result


def load_dataset(path: Path) -> tuple[pd.DataFrame, str]:
    """Read the original bytes once, check identity, never write to raw."""
    source = Path(path).read_bytes()
    digest = sha256(source).hexdigest()
    if digest != DATASET_SHA256:
        raise DatasetError("Source checksum differs from the approved original")
    try:
        frame = pd.read_csv(BytesIO(source))
    except (ValueError, pd.errors.ParserError) as exc:
        raise DatasetError("Invalid CSV") from exc
    return validate_dataset(frame), digest


def temporal_split(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    dates = pd.DatetimeIndex(frame["month"])
    expected = pd.date_range("2016-01-01", "2025-12-01", freq="MS")
    if not dates.equals(expected):
        raise DatasetError("Split requires the validated complete chronological dataset")
    train = frame.loc[frame["month"] < CUT].copy(deep=True)
    test = frame.loc[frame["month"] >= CUT].copy(deep=True)
    if len(train) != 96 or len(test) != 24 or train["month"].max() >= test["month"].min():
        raise DatasetError("Invalid eight-year/two-year split")
    return train, test


def training_summary(train: pd.DataFrame) -> dict:
    """EDA decisions see training only; no holdout distributions here."""
    if train["month"].max() >= CUT:
        raise DatasetError("EDA cannot include the holdout")
    annual = train.groupby(train["month"].dt.year)["revenue_usd"].mean()
    monthly = train.groupby(train["month"].dt.month)["revenue_usd"].mean()
    q1, q3 = train["revenue_usd"].quantile([0.25, 0.75])
    iqr = q3 - q1
    return {
        "period": [str(train["month"].min().date()), str(train["month"].max().date())],
        "rows": len(train), "revenue_description_usd": train["revenue_usd"].describe().to_dict(),
        "annual_mean_usd": {str(k): float(v) for k, v in annual.items()},
        "annual_growth_percent": {str(k): float(v) for k, v in (annual.pct_change().dropna() * 100).items()},
        "monthly_mean_usd": {str(k): float(v) for k, v in monthly.items()},
        "quarterly_mean_usd": {str(k): float(v) for k, v in train.groupby(train["month"].dt.quarter)["revenue_usd"].mean().items()},
        "numeric_correlations_training_only": train[list(NUMERIC)].corr().to_dict(),
        "iqr_extreme_count_retained": int(((train["revenue_usd"] < q1 - 1.5 * iqr) | (train["revenue_usd"] > q3 + 1.5 * iqr)).sum()),
        "structural_change_analysis": "Descriptive annual growth only; no causal change-point claim from eight annual observations.",
    }
