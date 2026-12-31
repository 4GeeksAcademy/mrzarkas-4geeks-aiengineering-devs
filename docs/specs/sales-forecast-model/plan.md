# Plan de implementación propuesto

**Aprobado para comenzar y ejecutado localmente en las fases independientes de K2.** La aprobación y resultados se registran en el checklist; K2 se resuelve mediante el supuesto posterior del propietario; aceptación externa/Git siguen pendientes. [Requisitos](spec.md), [tareas](tasks.md), [decisiones](research.md) y [contrato](data-contract.md) gobiernan el plan.

## D0 — límites, entorno y entrega documental

Reusar el monorepo real: docs/specs, Python 3.12 y proyecto uv services/central-api. No duplicar apps ni integrar con API/DB/Prefect. Reusar pandas, NumPy y pytest presentes; reusar convenciones de README bilingüe, process/eval y manifest de procedencia. Las funciones ETL de suministros/RAG no son features/métricas de ventas y no se importan por conveniencia. No hay notebook/modelo forecast anterior encontrado. El pipeline.py existente de business_performance conserva su comportamiento.

## Arquitectura compacta futura

```text
data/raw/healthcore_sales.csv                 # intocable
data/pipelines/sales_forecast/
  __init__.py
  dataset.py                                 # contrato, preparación, split
  features.py                                # calendario/lags/rolling
  forecast.py                                # baseline, RF, backtests, recursión
  evaluation.py                              # métricas y PSI/Gini/K2 ratificado
  uncertainty.py                             # calibración y bandas
  visualization.py                           # figuras estáticas
  pipeline.py                                # configuración/orquestación offline
  README.md / README.es.md
scripts/train_sales_forecast.py               # adaptador mínimo al pipeline
notebooks/sales_forecast.ipynb
tests/pipelines/sales_forecast/
data/process/sales_forecast/<run-id>/         # features/config/modelo opcional local
data/eval/sales_forecast/<run-id>/            # manifest,metrics,predictions,figures,tests
docs/model-training/SALES_FORECAST_REPORT.md
```

Esta estructura agrupa funciones afines y evita doce módulos vacíos. R06 reconcilia adaptador scripts del briefing con código reutilizable data/pipelines. Sin pyproject nuevo; módulos importables desde raíz como namespace data.pipelines.sales_forecast con notebook/CLI resolviendo raíz explícitamente, sin tocar imports de API. Tests propios con conftest local mínimo que añade raíz; no importar fixtures DB/backend. Packaging central no requiere force-include de ML mientras se ejecute desde checkout; si se busca distribución posterior, aprobar diseño separado.

## D1 — carga y EDA

Lectura CSV con pandas tras aprobación; validar contrato y SHA antes de cualquier operación. Selección consolidated, orden estable, errores de calidad explícitos. Informe de integridad completo separado de EDA decisoria training-only. Analizar curva mensual, medias por mes/trimestre/año, crecimiento anual observado, distribución/extremos, correlaciones de training y posibles rupturas; no afirmar que patrones del generador son resultados empíricos. Histórico completo sólo para integridad o figura final posterior a congelación.

## D2 — split y preparación causal

Corte 2024-01-01, 96/24 fechas; no split por filas/porcentaje. Sin scaling de árboles. Nulos según contrato; no imputar target. Features propuesta: sin/cos del mes, trimestre, índice de meses desde 2016-01, lag1/lag12, media pasada 3/12 (`shift(1)` antes de rolling). Warm-up de 12 meses training. No revenue contemporáneo, visitas contemporáneas ni ingreso medio contemporáneo; región constante eliminada. Feature selection sólo interna; comprobar por dependencia máxima timestamp<destino y perturbación de futuro. Estadísticas anuales/crecimiento sólo si demostradas útiles por folds causales; no añadidas por checklist.

## D3 — baseline, selección y forecast

Baseline seasonal naive 12, recursivo de 24 pasos. RF propuesto con random_state=42/n_jobs=1; grid inicial n_estimators=200, max_depth=[3,6], min_samples_leaf=[2,4], max_features=1.0; cuatro candidatos, no búsqueda exhaustiva. Orígenes de selección 2017-12 y 2018-12 con destinos24 meses, sin test; MAE promedio de trayectorias principal y RMSE desempate, menor complejidad siguiente desempate. Registrar soporte muy pequeño y métricas por origen; no garantizar candidato óptimo.

Opción de tendencia loglineal + RF residuos únicamente como candidato interno ratificado DEC-006, sin fórmula del generador. XGBoost no es dependencia propuesta por defecto. Todos los fit de transformaciones y tendencias son por fold. TimeSeriesSplit estándar de filas no obliga si no respeta trayectorias de 24 meses; usar splitter explícito por fechas equivalente.

Congelar features, parámetros, estrategia y nominal; calibrar con orígenes 2020-12…2021-12 (D6), después refit final de 96 meses menos warm-up. El motor recibe history hasta origen y calendario futuro; no recibe targets de test. El evaluador separado recibe y_test **después** de persistir predicciones y bandas. Walk-forward sólo opcional con resultados etiquetados distintos y sin influencia sobre resultado principal.

## D4 — entrenamiento reproducible y artefactos

Run-id basado en configuración/hash dataset/commit con sufijo de ejecución único para no sobrescribir resultados. Manifest: versión esquema, Python/deps, semilla, modelo/parámetros, SHA/ruta/origen CSV, commit y dirty status, split, features, warm-up, folds, timestamps de congelación/calibración/evaluación, nominal y método intervalos, métricas, errores y estado K2. Evitar secrets/env completos. Modelo serializado sólo si aporta reproducción, local en process; no cargar artefactos de terceros no confiables.

No modificar raw ni outputs existentes. Métricas/manifest/figuras ligeras se pueden proponer para versionado tras aprobación; modelos binarios/cache/features grandes locales por defecto. Antes de crear resultados confirmar gitignore vigente con el propietario, sin modificarlo por inferencia. No reusar almacenamiento Postgres/Prefect del ETL para una prueba offline.

## D5 — evaluación independiente

Aplicar fórmulas exactas research: MSE en USD²; MAE/RMSE/bias en USD; WAPE/MAPE/NRMSE%; R² separado; mejora de MAE frente seasonal naive. PSI dos variantes de ingresos con quintiles fijados training; PSI regional N/A. Gini normalizado de ordenación con supuestos; K2=R² según el supuesto adoptado en DEC-001. No omitir métricas obligatorias o afirmar DoD si están bloqueadas. Finanzas determina tolerancia y valoración de riesgo, no el algoritmo por MSE favorable.

## D6 — incertidumbre antes del test

Residuos absolutos por horizonte de 13 orígenes históricos, destinos máximo 2023-12. Configuración congelada antes de usar calibración. Cuantil 90% nearest-rank por h, envelope no decreciente Q_h y banda no negativa definidos en research. Registrar dependencia solapada, n_h=13, entrenamiento histórico pequeño y refit final diferente; nominal no garantiza cobertura. Evaluar cobertura/anchura/fallos por h y bloques de 6 meses sólo después de abrir test. No bootstrap iid, percentiles árboles como confianza o calibración final con residuos test. Orden de fases: **selección → calibración → refit → forecast → evaluación**.

## D7 — gráficos, notebook e informe

Figura principal estática PNG/SVG: título «HealthCore — ingresos mensuales reales y forecast fijo, 2024–2025», eje fechas y USD, real/predicción/baseline/límites, sombra nominal 90%, leyenda y corte. Gráficos complementarios: histórico con training/test, residuos/distribución, error por periodo/horizonte y comparación baseline; importancia por permutación sólo training-fold, sin inferencia causal. Nada interactivo ni dashboard.

Notebook de 18 secciones independientes: (1) objetivo negocio, (2) entorno, (3) carga, (4) contrato, (5) split, (6) EDA de training, (7) preparación, (8) features, (9) baseline, (10) algoritmo, (11) validación temporal, (12) fit definitivo, (13) predicciones, (14) métricas, (15) intervalos, (16) figuras, (17) conclusiones técnicas, (18) Finanzas. Aunque la narración conserve este orden, celda de calibración ejecuta **antes** de evaluación final; reutiliza módulos y resultados congelados, no calibra con residuos de celda 14. No dos implementaciones de split/features/fit/métricas. Kernel limpio, root discovery explícito, sin instalación en celdas.

Informe SALES_FORECAST_REPORT.md: Executive Summary; objetivo; dataset; periodos; algoritmo; justificación; configuración; baseline; métricas; incertidumbre; visualizaciones; evidencia anti-leakage; limitaciones; tests; viabilidad; recomendaciones. Separar resultados demostrados, estimaciones, supuestos, límites y decisiones abiertas. Un buen ranking o MSE no demuestra tolerancia monetaria ni beneficio clínico.

## D8 — testing y entrega futura

Los 16 tests obligatorios y TST-017–025 se detallan en [matriz](traceability-matrix.md). Fixtures sintéticos controlados exclusivamente para unitarias; original provisto para fit/evaluación. Pruebas de split/causalidad y metamórficas de perturbación del futuro; golden métricas independientes; integración offline de pipeline real; notebook/gráficos; no ejecutar contra DB o datos compartidos. Regresión backend/uis sólo si validación del cambio de deps lo exige y existe entorno sintético aislado aprobado; no se heredan conteos históricos como PASS actual.

Comandos **futuros**, desde raíz, no ejecutados en esta fase. Sólo después de aprobación SDD y autorización expresa de nuevas dependencias (DEC-003):

```sh
uv add --project services/central-api numpy scikit-learn matplotlib
uv add --project services/central-api --group dev ipykernel nbformat nbconvert
uv lock --project services/central-api --check
uv sync --project services/central-api --frozen --group dev
uv run --project services/central-api --frozen --no-sync python scripts/train_sales_forecast.py
uv run --project services/central-api --frozen --no-sync pytest tests/pipelines/sales_forecast -p no:cacheprovider
uv run --project services/central-api --frozen --no-sync python -m nbconvert --execute --to notebook --output-dir /private/tmp/healthcore-sales-notebook notebooks/sales_forecast.ipynb
```

pandas ya está directo; pytest dev; NumPy transitivo requiere declaración directa por uso del pipeline, conservar versión compatible del lock. Versiones sklearn/matplotlib/Jupyter se resolverán y revisarán con Python>=3.12,<3.13 y pandas 2.3.3/NumPy 2.5.5/pytest 8.4.2 presentes; no suponer compatibilidad sin sync/tests. XGB omitido por decisión principal. No pip/pipenv/uv init/otro proyecto. Si kernel correcto no existe, preparar con uv dentro del entorno local aprobado, sin instalaciones globales por inferencia. Compilación/sync podrían cambiar entorno y no están autorizados ahora.

## Fases y puertas

| Fase | Tareas | Puerta/evidencia |
|---|---|---|
| 0 preparación | TASK-001–002 | Rama y SDD; aprobación explícita; deps antes de install |
| 1 comprensión | TASK-003–004 | Contrato/hash/EDA de training |
| 2 preparación | TASK-005–007 | Split y anti-leakage P0 |
| 3 baseline/selección | TASK-008–010 | Backtests24 y configuración congelada |
| 6 calibración previa | TASK-011 | Residuos training-only; no test |
| 4 fit/forecast | TASK-012 | Manifest y forecast de 24 pasos sin reales futuros |
| 5 evaluación | TASK-013–017 | Métricas; K2 condicionado DEC-001 |
| 6 evaluación bandas | TASK-017 | Cobertura/anchura sin recalibrar |
| 7 reporting | TASK-018–019,022 | Figuras/notebook/informe |
| 8 validación/entrega | TASK-020–021,023 | DoD completa, revisión válida y autorizaciones Git |

Tests se escriben junto al componente; TASK-020 consolida cobertura, no aplaza los P0 hasta el final. TASK-016 puede avanzarse al recibir definición; no bloquea demás componentes, sí la finalización.

## Estrategia Git futura (no ejecutada)

Commits pequeños descriptivos separados documentación/implementación/tests/resultados; sólo tras aprobación expresa y validaciones. Push al fork origin/feature/sales-forecast-model y PR hacia main tras autorizaciones respectivas; no merge sin revisión. Antes de publicar actualizar base y revisar diferencias sin merge automático no autorizado. Descripción PR: problema/objetivo, algoritmo y razón, periodos96/24, métricas, baseline, figuras, tests, limitaciones y pendientes. No publicar un modelo con K2 no definido como entrega completa. Fuentes originales sin seguimiento no se incluyen automáticamente.


## Ejecución del plan — 2026-12-30

Dependencias aprobadas resueltas con uv0.9.18 temporal en `/private/tmp/uv-aarch64-apple-darwin/uv`, sin instalación global. Versiones bloqueadas: NumPy2.5.5, sklearn1.10.0, matplotlib3.11.2, ipykernel7.4.0, nbformat5.11.1 y nbconvert7.18.0. pandas2.3.3 y pytest8.4.2 se conservaron; **ninguna versión ya existente en uv.lock cambió**. Sync utilizó `--frozen --inexact --group dev` para conservar paquetes ajenos. El kernel se instaló sólo bajo `/private/tmp/healthcore-sales-jupyter`; su ejecución local necesitó sockets loopback, sin servicios externos. Variables Jupyter/IPython/Matplotlib apuntan a temporales, no se editaron archivos de entorno.

Se usó RF directo; el híbrido opcional permanece sin implementar. No hay imputadores aprendidos porque el contrato original rechaza nulos y las features de calendario/pasado sólo pierden el warm-up inicial; TST004 instrumenta el fit y confirma exclusivamente training. El output permite `data/eval/sales_forecast` y temporales del sistema, incluyendo el directorio temporal de macOS para pytest; prohíbe raw. No se serializa un modelo binario por ser opcional; configuración, versiones, código/lock hashes y sourceSHA permiten repetir el fit. Dos ejecuciones CLI se conservan sin sobrescribir; las del notebook/tests quedan en temporales.

Las métricas y parámetros se repitieron idénticos; no se ajustó algoritmo/calibración usando el test. Se añadieron después sólo guardas del baseline y metadata del manifiesto, verificadas en una nueva ejecución. Evidencia final:54pruebas ML,159 de regresión, notebook limpio. Ver checklist para comandos exactos y límites. K2 y decisiones de aceptación académica/Finanzas siguen separados del cálculo ya ejecutado. No commit/push/PR/deploy.


## Incremento DEC-001: K2=R²

Se adopta el supuesto explícito del propietario «supongamos que es R2». `k2_score` delega al R² existente; evaluación registra valor/nombre canónico/decisión, y manifiesto/CLI/report/notebook dejan de marcar K2 como bloqueado. No se alteran modelo, búsqueda, split, features, bandas, origen o dependencias. TST-012 valida seis casos independientes y tres entradas inválidas; total62 pruebas. Corrida nueva y notebook se ejecutan sin reutilizar ni sobrescribir artefactos previos. La revisión actual cubre este incremento; las afirmaciones de bloqueo de apartados históricos no son su estado vigente.


## Cierre y versionado aprobado

Se completó la figura training-only de tendencia/estacionalidad2016–2023 y se documentó el kernel temporal para reproducir el notebook. La primera prueba detectó una etiqueta 2024 por el margen automático del eje, sin datos futuros: se fijaron los límites exactos y el test pasó. Resultados de forecast y métricas idénticos al histórico.62 pruebas ML/159 de regresión y notebook final se ejecutaron nuevamente; no se retocó el estimador ni la calibración.

La autorización posterior «cierra y haz los commits» habilita cuatro commits locales por responsabilidad: (1) implementación/dependencias/fuentes/README; (2) pruebas/notebook; (3) resultados/informe; (4) especificación/trazabilidad/cierre. Se conservan las cuatro corridas y la copia CSV aportada por el propietario, sin borrarlas ni usarlas como origen alternativo. No archivos de entorno, infraestructura, CI, auth, DB, MemoryBank/Rules o aplicaciones ajenas. El borradorPR queda preparado localmente; push/PR/merge/despliegue requieren otra autorización.

Aceptación externa de PSI/MSE y umbrales de Finanzas se documentan como límites de la investigación, no como requisitos técnicos fallidos ni aprobaciones obtenidas. El cierre técnico local no declara viable el modelo para operación clínica o producción.

Los commits de implementación, pruebas y resultados se han creado: `6d72b34f323a5cf8afc125805212e1f4e17efdea`, `62a469432cb9549ec11f5e2531dc85ba0e606673`, `2e8e4fed889b383afb97018617b0b0049509ec5f`. Este commit cierra especificación/trazabilidad; no publica la rama. La verificación del primer commit confirma el dataset original y código del manifiesto byte a byte.
