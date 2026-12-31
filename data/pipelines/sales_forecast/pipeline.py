"""Reproducible offline experiment; frozen predictions precede holdout scoring."""
from dataclasses import asdict
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
import tempfile
from uuid import uuid4

import numpy as np
import pandas as pd

from .dataset import DATASET_SHA256, checksum, load_dataset, temporal_split, training_summary
from .evaluation import baseline_improvement, error_metrics, k2_score, normalized_gini, population_stability, psi_edges
from .features import FEATURES
from .forecast import fit_model, recursive_forecast, seasonal_naive, select_model
from .uncertainty import calibrate, interval_metrics, prediction_intervals
from .visualization import figures


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def validate_output_base(root: Path, output_base: Path | None) -> Path:
    allowed = Path(root).resolve() / "data/eval/sales_forecast"
    base = Path(output_base).resolve() if output_base else allowed
    temporary = Path(tempfile.gettempdir()).resolve()
    if base.is_relative_to(Path(root).resolve() / "data/raw") or not (
        base.is_relative_to(allowed) or base.is_relative_to(Path("/private/tmp"))
        or base.is_relative_to(Path("/tmp")) or base.is_relative_to(temporary)
    ):
        raise ValueError("Output must be in data/eval/sales_forecast or a temporary validation directory")
    return base


def evaluate_predictions(frame: pd.DataFrame, training_revenue) -> dict:
    """Only this stage consumes holdout actuals; no model selection or calibration."""
    dates = pd.DatetimeIndex(frame["month"])
    if not dates.equals(pd.date_range("2024-01-01", "2025-12-01", freq="MS")):
        raise ValueError("Final evaluation requires the twenty-four documented dates")
    y, p, b = (frame[c].to_numpy() for c in ("actual_usd", "predicted_usd", "baseline_usd"))
    model, baseline = error_metrics(y, p), error_metrics(y, b)
    edges = psi_edges(training_revenue)
    by_horizon = []
    for row in frame.itertuples():
        by_horizon.append({"horizon": int(row.horizon), "absolute_error_usd": float(abs(row.predicted_usd - row.actual_usd)),
                           **interval_metrics([row.actual_usd], [row.lower_usd], [row.upper_usd])})
    groups = {}
    for start in (1, 7, 13, 19):
        part = frame.loc[frame["horizon"].between(start, start + 5)]
        groups[f"{start}-{start + 5}"] = {**error_metrics(part["actual_usd"], part["predicted_usd"]),
                                        **interval_metrics(part["actual_usd"], part["lower_usd"], part["upper_usd"])}
    return {
        "model": model, "baseline": baseline,
        "baseline_mae_improvement_percent": baseline_improvement(model["mae_usd"], baseline["mae_usd"]),
        "normalized_gini": normalized_gini(y, p), "baseline_normalized_gini": normalized_gini(y, b),
        "psi_revenue_train_vs_test": population_stability(training_revenue, y, edges),
        "psi_revenue_actual_vs_predicted_test": population_stability(y, p, edges),
        "psi_bin_edges": [None if not np.isfinite(v) else float(v) for v in edges],
        "psi_endpoint_policy": "null endpoints mean -infinity/+infinity; left-open/right-closed bins",
        "psi_regional_visits": {"status": "NOT_APPLICABLE", "reason": "No observed US/UK visit series in supplied CSV"},
        "k2": {"status": "RESOLVED_BY_USER_ASSUMPTION", "value": k2_score(y, p),
               "baseline_value": k2_score(y, b), "metric": "r_squared", "decision": "DEC-001",
               "reason": "User explicitly adopted K2=R² for this exercise; not an academic confirmation or Bayesian K2"},
        "interval": interval_metrics(y, frame["lower_usd"], frame["upper_usd"]),
        "by_horizon": by_horizon, "horizon_groups": groups,
        "business_viability": "UNDETERMINED: Finance has not specified error/risk acceptance thresholds",
    }


def report(manifest: dict, metrics: dict) -> str:
    model, baseline, interval = metrics["model"], metrics["baseline"], metrics["interval"]
    table = "\n".join(f"| {key} | {model[key]:,.4f} | {baseline[key]:,.4f} |" for key in
                      ("mse_usd_squared", "mae_usd", "rmse_usd", "wape_percent", "mape_percent", "r_squared", "bias_usd", "nrmse_percent"))
    return f'''# HealthCore — Sales Forecast Report

## 1. Executive Summary

Forecast fijo de 24 meses sobre el dataset sintético original. Random Forest: MAE **{model['mae_usd']:,.2f} USD**, WAPE **{model['wape_percent']:.2f}%**. Mejora de MAE frente a seasonal naive: **{metrics['baseline_mae_improvement_percent']:.2f}%**. Cobertura empírica: **{interval['coverage_percent']:.2f}%**, nominal 90%. Interpretación aprobada para este ejercicio: **K2=R²**, valor **{metrics['k2']['value']:.4f}** (DEC-001, supuesto del propietario). Estos resultados no autorizan producción ni demuestran viabilidad financiera real.

## 2. Objetivo de negocio

Evaluar si el histórico permite anticipar ingresos y con qué error/riesgo antes de invertir en un dashboard. Tom Callahan y Sandra Okonkwo deben definir tolerancias; ningún umbral se ha inventado.

## 3. Dataset utilizado

data/raw/healthcore_sales.csv: 120 meses consolidated, USD, sintético determinista según briefing. SHA-256: `{manifest['dataset_sha256']}`. Sin pacientes, datos clínicos ni desagregación regional. El CSV permanece inalterado.

## 4. Periodos de entrenamiento y prueba

2016-01 a 2023-12: 96 meses de desarrollo, 84 ejemplos tras warm-up12. Holdout independiente 2024-01 a 2025-12: 24 meses. Origen fijo2023-12; ninguna venta real posterior alimenta el forecast.

## 5. Algoritmo seleccionado

RandomForestRegressor directo sobre ingresos positivos con features causales de calendario, lag1/12 y medias pasadas3/12. Sin escalado y sin visitas/ingreso medio contemporáneos. No se ha implementado el híbrido de tendencia ni XGBoost optativo.

## 6. Justificación de selección

Cuatro configuraciones RF, dos backtests de horizonte24 íntegros, con orígenes2017-12/2018-12; selección por MAE y desempate RMSE/complejidad. No se usó holdout ni calibración para elegir. Soporte muy pequeño: sólo12/24 ejemplos en esos ajustes; precisión del ganador no garantiza optimalidad. RF evita una dependencia XGB adicional; ambas familias tienen límites de extrapolación.

## 7. Configuración y reproducibilidad

Configuración: `{json.dumps(manifest['model_config'], sort_keys=True)}`. Python {manifest['python']}; versiones, features, semilla42, commit y hashes en manifest.json. Configuración/predicciones/bandas se congelaron antes de scoring. Sin reentrenamiento automático, API, DB o servicios externos.

## 8. Baseline

Seasonal naive12 desde el mismo origen: 2024 repite2023 y 2025 repite los valores predichos para2024. MAE **{baseline['mae_usd']:,.2f} USD**, WAPE **{baseline['wape_percent']:.2f}%**. Misma disponibilidad y fechas que RF.

## 9. Métricas de evaluación

| Métrica (unidad en nombre) | Random Forest | Baseline |
|---|---:|---:|
{table}

MSE en USD²; MAE/RMSE/bias en USD; WAPE/MAPE/NRMSE en %. NRMSE=100·RMSE/media real; MSE/media² es una normalización cuadrática distinta. Normalized Gini RF: {metrics['normalized_gini']:.4f}; mide ranking, no exactitud monetaria ni anomalías. PSI training/test de ingresos: {metrics['psi_revenue_train_vs_test']['psi']:.4f}; PSI reales/predichos test: {metrics['psi_revenue_actual_vs_predicted_test']['psi']:.4f}. Cinco bins de training con epsilon1e-6 renormalizado; no son métricas de error individual. PSI visitas regionales no calculable; no se fabricó75/25. K2=R² por supuesto explícito del propietario (DEC-001): **{metrics['k2']['value']:.4f}**. Se conserva el nombre canónico r_squared y la procedencia del alias; no es el K2 de redes bayesianas.

## 10. Incertidumbre

Intervalos empíricos nominales90% con residuos absolutos por horizonte de13 orígenes2020-12…2021-12, destinos máximo2023-12. Quantil nearest-rank y envelope no decreciente; límite inferior >=0. Cobertura **{interval['coverage_percent']:.2f}%**; anchura media **{interval['mean_width_usd']:,.2f} USD**; infrapredicción **{interval['underprediction_percent']:.2f}%**; sobrepredicción **{interval['overprediction_percent']:.2f}%**. Detalle por h/grupos6 en metrics.json. Dependencia solapada y refit final impiden garantizar90%; no son intervalos de confianza.

## 11. Visualizaciones

![Reales, forecast y bandas](figures/forecast.png)

![Historia y split](figures/history.png)

![Tendencia y estacionalidad exclusivas del entrenamiento](figures/training.png)

![Residuos temporales y distribución](figures/residuals.png)

![Error y anchura por horizonte](figures/horizon.png)

Figuras estáticas con USD, fechas, leyenda y nominal. SVG disponibles junto a PNG. Sin dashboard.

## 12. Evidencia de ausencia de leakage

APIs de fit/selección/calibración reciben sólo training; fit_dates termina2023-12. Features se construyen con buffers anteriores al destino; el año2 usa predicciones del año1. predictions-frozen.csv y su SHA se escriben antes de incorporar actual_usd. Residuos de calibración y sus fechas están en calibration-residuals.csv. Tests de perturbación del futuro, spies de fit y checksum verifican el contrato; ver validation.json para pruebas ejecutadas, sin asumirlas por este informe.

## 13. Limitaciones

Serie sintética; sólo96 meses para desarrollo y24 para scoring. Árboles directos no extrapolan bien crecimiento; errores y cobertura pueden empeorar en horizontes largos. Folds pequeños, residuos dependientes y falta de series regionales limitan inferencia. No se ajustó el modelo después de observar test. Gini no detecta automáticamente caídas atípicas.

## 14. Pruebas y verificación

Consultar validation.json del expediente de ejecución para comandos/resultados. El pipeline no afirma que pytest haya pasado por generar este reporte. TST-012 verifica la interpretación K2=R² con casos de SSE/SST calculados independientemente, negativos, observaciones constantes y entradas inválidas. La equivalencia se adopta como supuesto del ejercicio, no como confirmación académica. No hay validación clínica ni regresión de sistemas compartidos.

## 15. Conclusiones de viabilidad

**Demostrado:** ejecución offline, métricas anteriores y comparación bajo un origen fijo. **Estimaciones:** bandas empíricas nominales90%. **Supuestos:** patrones históricos relevantes y disponibilidad del histórico. **Limitaciones:** síntesis, escasez, extrapolación y dependencia. **Decisión adoptada:** K2=R² para este ejercicio. **Pendiente:** criterio financiero, aceptación de PSI/MSE del curso y entrega Git autorizada. Viabilidad de negocio **UNDETERMINED**; resolver K2 no concede aprobación financiera o de producción. Una métrica favorable no cambia esa conclusión.

## 16. Recomendaciones

Mantener explícito el supuesto K2=R² y obtener umbrales de Finanzas; revisar resultados por horizonte y cobertura. Para una fase real se necesitaría histórico financiero original aprobado y nueva evaluación independiente. Cualquier nuevo diseño se valida internamente y con un nuevo holdout, sin optimizar retrospectivamente2024–2025. Sin permisos de commit/push/PR, piloto o despliegue.
'''


def run_experiment(root: Path, output_base: Path | None = None) -> Path:
    root = Path(root).resolve()
    base = validate_output_base(root, output_base)
    source = root / "data/raw/healthcore_sales.csv"
    frame, digest = load_dataset(source)
    train, test = temporal_split(frame)
    # Holdout actuals remain outside all decision-making and prediction APIs.
    eda = training_summary(train)
    config, selection = select_model(train)
    calibration, residuals = calibrate(train, config)
    fitted = fit_model(train[["month", "revenue_usd"]], config)
    frozen = recursive_forecast(fitted, train[["month", "revenue_usd"]])
    frozen["baseline_usd"] = seasonal_naive(train[["month", "revenue_usd"]])
    frozen["lower_usd"], frozen["upper_usd"] = prediction_intervals(frozen["predicted_usd"], calibration)
    run_id = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}-{uuid4().hex[:8]}"
    directory = base / run_id
    directory.mkdir(parents=True, exist_ok=False)
    frozen_path = directory / "predictions-frozen.csv"
    frozen.to_csv(frozen_path, index=False)
    frozen_hash = checksum(frozen_path)
    frozen_at = datetime.now(timezone.utc).isoformat()
    residuals.to_csv(directory / "calibration-residuals.csv", index=False)
    write_json(directory / "selection.json", {"selected": asdict(config), "candidates": selection})
    write_json(directory / "eda-training.json", eda)
    scored = frozen.copy(deep=True)
    if not pd.DatetimeIndex(scored["month"]).equals(pd.DatetimeIndex(test["month"])):
        raise ValueError("Holdout date alignment failed")
    scored["actual_usd"] = test["revenue_usd"].to_numpy()
    metrics = evaluate_predictions(scored, train["revenue_usd"].to_numpy())
    if checksum(source) != DATASET_SHA256 or checksum(frozen_path) != frozen_hash:
        raise ValueError("Immutable source or frozen predictions changed")
    scored.to_csv(directory / "predictions.csv", index=False)
    write_json(directory / "metrics.json", metrics)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    dirty = bool(subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"], text=True).strip())
    code_hashes = {p.name: checksum(p) for p in Path(__file__).parent.glob("*.py")}
    manifest = {
        "schema_version": 1, "run_id": run_id, "status": "COMPUTED", "source_kind": "supplied synthetic monthly dataset",
        "dataset_path": "data/raw/healthcore_sales.csv", "dataset_sha256": digest, "dataset_sha256_after": checksum(source),
        "git_commit": commit, "git_dirty": dirty, "python": platform.python_version(),
        "versions": {name: version(name) for name in ("numpy", "pandas", "scikit-learn", "scipy", "joblib", "threadpoolctl", "matplotlib")},
        "dependency_lock_sha256": checksum(root / "services/central-api/uv.lock"),
        "estimator_parameters": fitted.model.get_params(deep=False),
        "code_sha256": code_hashes, "model_config": asdict(config), "features": list(FEATURES),
        "training_period": ["2016-01-01", "2023-12-01"], "test_period": ["2024-01-01", "2025-12-01"],
        "training_rows": 96, "fit_rows": len(fitted.fit_dates), "test_rows": 24, "warmup_months": 12,
        "fit_dates": [str(d.date()) for d in fitted.fit_dates], "selection": selection,
        "calibration": asdict(calibration), "interval_method": "historical_absolute_residual_nearest_rank_envelope",
        "predictions_frozen_at": frozen_at, "scored_at": datetime.now(timezone.utc).isoformat(),
        "frozen_predictions_sha256": frozen_hash, "metrics_sha256": checksum(directory / "metrics.json"),
        "business_error_threshold": None, "k2_status": "RESOLVED_AS_R_SQUARED_USER_ASSUMPTION",
        "metric_aliases": {"K2": "r_squared"}, "deployment_authorized": False,
    }
    write_json(directory / "manifest.json", manifest)
    figures(scored, frame, directory / "figures")
    (directory / "SALES_FORECAST_REPORT.md").write_text(report(manifest, metrics))
    return directory
