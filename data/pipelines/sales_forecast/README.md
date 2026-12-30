# Monthly sales forecast

Offline feasibility experiment on the supplied **synthetic** monthly consolidated
revenue dataset. Code and dependencies use the existing central API uv project;
the experiment does not start the API, connect to a database or use Prefect.

From the monorepo root, with the approved dependencies installed:

```sh
uv sync --project services/central-api --frozen --inexact --group dev
uv run --project services/central-api --frozen --no-sync python scripts/train_sales_forecast.py
uv run --project services/central-api --frozen --no-sync pytest tests/pipelines/sales_forecast -p no:cacheprovider
```

Each execution creates a unique directory in `data/eval/sales_forecast/` with
manifest, selection, training-only EDA, historical calibration residuals, frozen
predictions, evaluated metrics, PNG/SVG figures and a report. `--output-base`
may select an isolated temporary directory for validation. No source or prior
run is overwritten. Do not automatically commit generated artifacts.

Training: 2016–2023, 96 months (84 supervised examples after warm-up). Test:
2024–2025, 24 months. The model and seasonal baseline forecast recursively from
one fixed origin; neither uses holdout actuals as later features. Random Forest
is selected by two internal 24-month backtests; residual bands use 13 subsequent
historical origins with destinations no later than December 2023. Nominal 90%
bands are empirical and have no guaranteed coverage under temporal dependence.

MSE is in USD²; MAE/RMSE/bias in USD, WAPE/MAPE/NRMSE in percent. Gini is a
normalized ranking statistic, PSI a distribution comparison with training bins.
For this exercise the user explicitly adopted K2=R² (DEC-001). This is an exercise-specific assumption, not Bayesian K2 or academic confirmation.
Regional visits PSI is not calculable with consolidated-only data. Finance has
not specified error/risk thresholds. Successful execution is not a completed
Definition of Done, business viability, regulatory certification or deployment
approval. See the [SDD](../../../docs/specs/sales-forecast-model/spec.md).

The notebook imports these modules. Run it with a kernel from the same uv
environment; no installation commands are embedded in cells. Outputs are
temporary when the notebook runs. Fixtures used by unit tests are synthetic;
training/evaluation use the original supplied CSV and verify its SHA-256.

*Español: [README.es.md](README.es.md).*

## Reproducing the notebook

Register the existing uv environment as a temporary kernel; these commands do not install dependencies globally. Set the temporary cache/runtime directories when the sandbox cannot write to the user home. The notebook writes its own experiment to a temporary directory.

```sh
uv run --project services/central-api --frozen --no-sync python -m ipykernel install --prefix /private/tmp/healthcore-sales-jupyter --name healthcore-sales --display-name 'HealthCore Sales (uv)'
JUPYTER_PATH=/private/tmp/healthcore-sales-jupyter/share/jupyter JUPYTER_RUNTIME_DIR=/private/tmp/healthcore-sales-jupyter-runtime IPYTHONDIR=/private/tmp/healthcore-sales-ipython MPLCONFIGDIR=/private/tmp/healthcore-sales-matplotlib uv run --project services/central-api --frozen --no-sync python -m nbconvert --execute --to notebook --ExecutePreprocessor.timeout=180 --output-dir /private/tmp/healthcore-sales-notebook notebooks/sales_forecast.ipynb
```
