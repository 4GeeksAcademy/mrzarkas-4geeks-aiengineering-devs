# Pronóstico mensual de ventas

Experimento offline de viabilidad sobre ingresos consolidados mensuales
**sintéticos** provistos. Usa el proyecto uv existente de la API central sin
arrancar API, conectar a base de datos ni utilizar Prefect.

Desde la raíz, con las dependencias autorizadas instaladas:

```sh
uv sync --project services/central-api --frozen --inexact --group dev
uv run --project services/central-api --frozen --no-sync python scripts/train_sales_forecast.py
uv run --project services/central-api --frozen --no-sync pytest tests/pipelines/sales_forecast -p no:cacheprovider
```

Cada ejecución crea un directorio único en `data/eval/sales_forecast/` con
manifiesto, selección, EDA sólo de training, residuos históricos de calibración,
predicciones congeladas, métricas evaluadas, figuras PNG/SVG e informe.
`--output-base` permite un directorio temporal aislado para validación. Nunca se
sobrescriben el origen ni ejecuciones anteriores. No versionar automáticamente
los artefactos generados.

Training 2016–2023: 96 meses, 84 ejemplos tras warm-up. Test 2024–2025: 24 meses.
Modelo y baseline estacional generan un forecast recursivo desde un origen fijo,
sin reales del test como features posteriores. RF se selecciona mediante dos
backtests internos de 24 meses; las bandas usan 13 orígenes históricos posteriores
con destinos hasta diciembre de 2023. Son empíricas, nominal 90%, sin cobertura
garantizada bajo dependencia temporal.

MSE en USD²; MAE/RMSE/bias en USD; WAPE/MAPE/NRMSE en %. Gini mide ordenación
normalizada y PSI compara distribuciones con bins de training. Para este ejercicio, el propietario adoptó expresamente K2=R² (DEC-001). Es un supuesto local del ejercicio, no el K2 de redes bayesianas ni una confirmación académica. PSI de visitas regionales no
calculable con datos sólo consolidados. Finanzas no ha definido umbrales de error
y riesgo. Una ejecución correcta no completa la DoD ni demuestra viabilidad,
cumplimiento normativo o autorización de despliegue. Ver [SDD](../../../docs/specs/sales-forecast-model/spec.md).

El notebook importa estos módulos y debe usar un kernel del mismo entorno uv;
no instala dependencias en celdas. Sus salidas son temporales. Los fixtures de
pruebas son sintéticos; entrenamiento/evaluación usan el CSV original provisto
y verifican su SHA-256.

*English: [README.md](README.md).*

## Reproducir el notebook

Registrar el entorno uv existente como kernel temporal; estos comandos no instalan dependencias globales. Usar directorios temporales de caché/runtime cuando el sandbox no pueda escribir en el home. El notebook guarda su experimento en un directorio temporal.

```sh
uv run --project services/central-api --frozen --no-sync python -m ipykernel install --prefix /private/tmp/healthcore-sales-jupyter --name healthcore-sales --display-name 'HealthCore Sales (uv)'
JUPYTER_PATH=/private/tmp/healthcore-sales-jupyter/share/jupyter JUPYTER_RUNTIME_DIR=/private/tmp/healthcore-sales-jupyter-runtime IPYTHONDIR=/private/tmp/healthcore-sales-ipython MPLCONFIGDIR=/private/tmp/healthcore-sales-matplotlib uv run --project services/central-api --frozen --no-sync python -m nbconvert --execute --to notebook --ExecutePreprocessor.timeout=180 --output-dir /private/tmp/healthcore-sales-notebook notebooks/sales_forecast.ipynb
```
