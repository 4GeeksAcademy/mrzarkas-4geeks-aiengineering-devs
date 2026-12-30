"""Static figures suitable for Finance; no dashboard or external services."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd


def figures(frame: pd.DataFrame, historical: pd.DataFrame, directory: Path) -> list[Path]:
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    paths = []

    def save(fig, name):
        for extension in ("png", "svg"):
            path = directory / f"{name}.{extension}"
            fig.savefig(path, dpi=160, bbox_inches="tight")
            paths.append(path)
        plt.close(fig)

    money = FuncFormatter(lambda value, _: f"${value / 1_000_000:.1f}M")
    with plt.rc_context({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False}):
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.fill_between(frame["month"], frame["lower_usd"], frame["upper_usd"], color="#3b82f6", alpha=.16,
                        label="Empirical prediction interval · nominal 90%")
        ax.plot(frame["month"], frame["actual_usd"], color="#163c35", label="Actual revenue", linewidth=2)
        ax.plot(frame["month"], frame["predicted_usd"], color="#2563eb", label="Random Forest", linewidth=2)
        ax.plot(frame["month"], frame["baseline_usd"], color="#b45309", linestyle="--", label="Seasonal naive (12 months)")
        ax.plot(frame["month"], frame["lower_usd"], color="#3b82f6", linewidth=.6, label="Lower bound")
        ax.plot(frame["month"], frame["upper_usd"], color="#3b82f6", linewidth=.6, label="Upper bound")
        ax.set(title="HealthCore — monthly revenue, fixed-origin 24-month forecast\nIndependent evaluation: January 2024–December 2025",
               ylabel="Monthly revenue · USD", xlabel="Month")
        ax.yaxis.set_major_formatter(money)
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        ax.grid(alpha=.15)
        ax.legend(loc="upper left", ncol=2, fontsize=9)
        fig.autofmt_xdate()
        save(fig, "forecast")

        fig, ax = plt.subplots(figsize=(12, 4))
        ax.plot(historical["month"], historical["revenue_usd"], color="#163c35", label="Historical revenue")
        ax.axvline(pd.Timestamp("2024-01-01"), color="#b45309", linestyle="--", label="Training / holdout boundary")
        ax.set(title="HealthCore — complete supplied synthetic history (2016–2025)", ylabel="USD", xlabel="Month")
        ax.yaxis.set_major_formatter(money)
        ax.legend()
        save(fig, "history")

        training = historical.loc[historical["month"] < pd.Timestamp("2024-01-01")]
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        axes[0].plot(training["month"], training["revenue_usd"], color="#163c35")
        axes[0].set(title="Training-only revenue (2016–2023)", ylabel="Monthly revenue · USD", xlabel="Month")
        axes[0].set_xlim(training["month"].min(), training["month"].max())
        axes[0].yaxis.set_major_formatter(money)
        monthly_mean = training.groupby(training["month"].dt.month)["revenue_usd"].mean()
        axes[1].plot(monthly_mean.index, monthly_mean.values, marker="o", color="#2563eb")
        axes[1].set(title="Training-only monthly seasonality", xlabel="Calendar month", ylabel="Mean revenue · USD")
        axes[1].set_xticks(range(1, 13))
        axes[1].yaxis.set_major_formatter(money)
        fig.autofmt_xdate()
        save(fig, "training")

        error = frame["predicted_usd"] - frame["actual_usd"]
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        axes[0].plot(frame["month"], error, marker="o", color="#2563eb")
        axes[0].axhline(0, color="#64748b", linewidth=1)
        axes[0].set(title="Prediction minus actual", ylabel="Error · USD", xlabel="Month")
        axes[0].xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        axes[1].hist(error, bins=6, color="#2563eb", alpha=.7)
        axes[1].set(title="Holdout residual distribution", xlabel="Error · USD", ylabel="Months")
        fig.autofmt_xdate()
        save(fig, "residuals")

        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        axes[0].plot(frame["horizon"], np.abs(error), label="RF", marker="o", color="#2563eb")
        axes[0].plot(frame["horizon"], np.abs(frame["baseline_usd"] - frame["actual_usd"]), label="Seasonal naive", color="#b45309")
        axes[0].set(title="Absolute error by forecast horizon", xlabel="Months from cutoff", ylabel="USD")
        axes[0].legend()
        axes[1].plot(frame["horizon"], frame["upper_usd"] - frame["lower_usd"], color="#2563eb", marker="o")
        axes[1].set(title="Empirical interval width", xlabel="Months from cutoff", ylabel="USD")
        save(fig, "horizon")
    return paths
