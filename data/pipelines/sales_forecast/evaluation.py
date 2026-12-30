"""Explicit metrics; K2 is an exercise-specific R² alias approved in DEC-001."""
import numpy as np


def paired(actual, predicted) -> tuple[np.ndarray, np.ndarray]:
    y, p = np.asarray(actual, dtype=float), np.asarray(predicted, dtype=float)
    if y.ndim != 1 or p.shape != y.shape or not y.size or not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError("Metrics require equally sized nonempty finite vectors")
    return y, p


def error_metrics(actual, predicted) -> dict:
    y, p = paired(actual, predicted)
    error = p - y
    mse = float(np.mean(error ** 2))
    total, variance, mean = float(np.abs(y).sum()), float(np.sum((y - y.mean()) ** 2)), float(y.mean())
    return {
        "mse_usd_squared": mse, "rmse_usd": float(np.sqrt(mse)), "mae_usd": float(np.abs(error).mean()),
        "wape_percent": float(100 * np.abs(error).sum() / total) if total else None,
        "mape_percent": float(100 * np.mean(np.abs(error / y))) if (y != 0).all() else None,
        "mape_zero_actual_count": int((y == 0).sum()),
        "r_squared": float(1 - np.sum(error ** 2) / variance) if variance else None,
        "bias_usd": float(error.mean()),
        "nrmse_percent": float(100 * np.sqrt(mse) / mean) if mean > 0 else None,
        "normalized_mse_percent": float(100 * mse / mean ** 2) if mean > 0 else None,
        "observations": len(y),
    }


def baseline_improvement(model_mae: float, baseline_mae: float) -> float | None:
    if not np.isfinite([model_mae, baseline_mae]).all() or min(model_mae, baseline_mae) < 0:
        raise ValueError("MAE values must be finite and nonnegative")
    return float(100 * (baseline_mae - model_mae) / baseline_mae) if baseline_mae else None


def psi_edges(training) -> np.ndarray:
    values = np.asarray(training, dtype=float)
    if values.ndim != 1 or not values.size or not np.isfinite(values).all():
        raise ValueError("Bins need finite training observations")
    if np.ptp(values) == 0:
        return np.array([-np.inf, np.inf])
    cuts = np.unique(np.quantile(values, [0.2, 0.4, 0.6, 0.8]))
    return np.r_[-np.inf, cuts, np.inf]


def psi_from_proportions(reference, evaluated, epsilon: float = 1e-6) -> float:
    p, q = paired(reference, evaluated)
    if (p < 0).any() or (q < 0).any() or not np.isclose(p.sum(), 1) or not np.isclose(q.sum(), 1):
        raise ValueError("Histogram proportions must be nonnegative and sum to one")
    if not np.isfinite(epsilon) or not 0 < epsilon < 1:
        raise ValueError("Invalid smoothing epsilon")
    p, q = np.maximum(p, epsilon), np.maximum(q, epsilon)
    p, q = p / p.sum(), q / q.sum()
    return float(np.sum((q - p) * np.log(q / p)))


def population_stability(reference, evaluated, edges: np.ndarray) -> dict:
    if not (len(edges) >= 2 and edges[0] == -np.inf and edges[-1] == np.inf and (np.diff(edges) > 0).all()):
        raise ValueError("Bins must be ordered with infinite endpoints")
    proportions = []
    for vector in (reference, evaluated):
        values = np.asarray(vector, dtype=float)
        if values.ndim != 1 or not values.size or not np.isfinite(values).all():
            raise ValueError("PSI needs finite nonempty vectors")
        bins = np.searchsorted(edges[1:-1], values, side="left")
        proportions.append(np.bincount(bins, minlength=len(edges) - 1) / len(values))
    return {"psi": psi_from_proportions(*proportions), "reference_proportions": proportions[0].tolist(),
            "evaluated_proportions": proportions[1].tolist(), "effective_bins": len(edges) - 1,
            "degenerate_reference_bins": len(edges) == 2, "epsilon": 1e-6}


def normalized_gini(actual, predicted) -> float | None:
    """Stable input order is chronological; concentration area divided by ideal area."""
    y, p = paired(actual, predicted)
    if (y < 0).any():
        raise ValueError("Gini needs nonnegative actuals")
    if y.size < 2 or y.sum() == 0 or np.ptp(y) == 0:
        return None

    def area(score):
        order = np.argsort(-score, kind="stable")
        return (np.cumsum(y[order]).sum() / y.sum() - (len(y) + 1) / 2) / len(y)

    if np.ptp(p) == 0:
        return 0.0
    return float(area(p) / area(y))


def k2_score(actual, predicted) -> float | None:
    """User-approved interpretation K2=R² for this exercise, not Bayesian K2.

    Return 1 - SSE/SST; constant actuals or one observation return None.
    Reuse the existing metric calculation to avoid two implementations of R².
    """
    return error_metrics(actual, predicted)["r_squared"]
