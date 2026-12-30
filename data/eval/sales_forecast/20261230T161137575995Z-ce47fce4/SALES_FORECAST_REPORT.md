# HealthCore — Sales Forecast Report

## 1. Executive Summary

Forecast fijo de 24 meses sobre el dataset sintético original. Random Forest: MAE **165,691.64 USD**, WAPE **4.92%**. Mejora de MAE frente a seasonal naive: **19.81%**. Cobertura empírica: **87.50%**, nominal 90%. K2 permanece BLOCKED. Estos resultados no autorizan producción ni demuestran viabilidad financiera real.

## 2. Objetivo de negocio

Evaluar si el histórico permite anticipar ingresos y con qué error/riesgo antes de invertir en un dashboard. Tom Callahan y Sandra Okonkwo deben definir tolerancias; ningún umbral se ha inventado.

## 3. Dataset utilizado

data/raw/healthcore_sales.csv: 120 meses consolidated, USD, sintético determinista según briefing. SHA-256: `bb4dd5128049d7efdaccac4c3cd1d166b2e1fe56bcaca0bd9a4084b01345be7c`. Sin pacientes, datos clínicos ni desagregación regional. El CSV permanece inalterado.

## 4. Periodos de entrenamiento y prueba

2016-01 a 2023-12: 96 meses de desarrollo, 84 ejemplos tras warm-up de 12 meses. Holdout independiente 2024-01 a 2025-12: 24 meses. Origen fijo 2023-12; ninguna venta real posterior alimenta el forecast.

## 5. Algoritmo seleccionado

RandomForestRegressor directo sobre ingresos positivos con features causales de calendario, lag1/12 y medias pasadas 3/12. Sin escalado y sin visitas/ingreso medio contemporáneos. No se ha implementado el híbrido de tendencia ni XGBoost optativo.

## 6. Justificación de selección

Cuatro configuraciones RF, dos backtests de horizonte de 24 meses íntegros, con orígenes 2017-12/2018-12; selección por MAE y desempate RMSE/complejidad. No se usó holdout ni calibración para elegir. Soporte muy pequeño: sólo 12/24 ejemplos en esos ajustes; precisión del ganador no garantiza optimalidad. RF evita una dependencia XGB adicional; ambas familias tienen límites de extrapolación.

## 7. Configuración y reproducibilidad

Configuración: `{"max_depth": 6, "max_features": 1.0, "min_samples_leaf": 2, "n_estimators": 200, "n_jobs": 1, "random_state": 42}`. Python 3.12.11; versiones, features, semilla 42, commit y hashes en manifest.json. Configuración/predicciones/bandas se congelaron antes de scoring. Sin reentrenamiento automático, API, DB o servicios externos.

## 8. Baseline

Seasonal naive 12 desde el mismo origen: 2024 repite 2023 y 2025 repite los valores predichos para 2024. MAE **206,632.52 USD**, WAPE **6.14%**. Misma disponibilidad y fechas que RF.

## 9. Métricas de evaluación

| Métrica (unidad en nombre) | Random Forest | Baseline |
|---|---:|---:|
| mse_usd_squared | 41,835,839,100.0996 | 58,898,598,976.1089 |
| mae_usd | 165,691.6400 | 206,632.5242 |
| rmse_usd | 204,538.1116 | 242,690.3356 |
| wape_percent | 4.9215 | 6.1376 |
| mape_percent | 4.8084 | 6.1255 |
| r_squared | 0.6694 | 0.5346 |
| bias_usd | 2,855.7421 | -197,277.6217 |
| nrmse_percent | 6.0754 | 7.2086 |

MSE en USD²; MAE/RMSE/bias en USD; WAPE/MAPE/NRMSE en %. NRMSE=100·RMSE/media real; MSE/media² es una normalización cuadrática distinta. Normalized Gini RF: 0.9087; mide ranking, no exactitud monetaria ni anomalías. PSI training/test de ingresos: 6.0768; PSI reales/predichos test: 0.0190. Cinco bins de training con epsilon 1e-6 renormalizado; no son métricas de error individual. PSI visitas regionales no calculable; no se fabricó 75/25. K2: **BLOCKED, DEC-001**; R² se muestra separadamente.

## 10. Incertidumbre

Intervalos empíricos nominales del 90% con residuos absolutos por horizonte de 13 orígenes 2020-12…2021-12, destinos máximo 2023-12. Quantil nearest-rank y envelope no decreciente; límite inferior >=0. Cobertura **87.50%**; anchura media **685,647.53 USD**; infrapredicción **4.17%**; sobrepredicción **8.33%**. Detalle por h/grupos de 6 meses en metrics.json. Dependencia solapada y refit final impiden garantizar el 90%; no son intervalos de confianza.

## 11. Visualizaciones

![Reales, forecast y bandas](figures/forecast.png)

![Historia y split](figures/history.png)

![Residuos temporales y distribución](figures/residuals.png)

![Error y anchura por horizonte](figures/horizon.png)

Figuras estáticas con USD, fechas, leyenda y nominal. SVG disponibles junto a PNG. Sin dashboard.

## 12. Evidencia de ausencia de leakage

APIs de fit/selección/calibración reciben sólo training; fit_dates termina 2023-12. Features se construyen con buffers anteriores al destino; el año 2 usa predicciones del año 1. predictions-frozen.csv y su SHA se escriben antes de incorporar actual_usd. Residuos de calibración y sus fechas están en calibration-residuals.csv. Tests de perturbación del futuro, spies de fit y checksum verifican el contrato; ver validation.json para pruebas ejecutadas, sin asumirlas por este informe.

## 13. Limitaciones

Serie sintética; sólo 96 meses para desarrollo y 24 para scoring. Árboles directos no extrapolan bien crecimiento; errores y cobertura pueden empeorar en horizontes largos. Folds pequeños, residuos dependientes y falta de series regionales limitan inferencia. No se ajustó el modelo después de observar test. Gini no detecta automáticamente caídas atípicas.

## 14. Pruebas y verificación

Validación ejecutada: **54 pruebas de forecasting y 159 de regresión, sin fallos ni skips**. Notebook completo ejecutado, sin errores; métricas/predicciones coinciden entre dos corridas CLI y notebook. Consultar [validation.json](validation.json), [tests.xml](tests.xml) y [regression.xml](regression.xml) del expediente de ejecución para comandos/resultados. El pipeline no afirma que pytest haya pasado por generar este reporte. TST-012 no puede validar K2 sin definición académica y sigue BLOCKED, aunque una prueba verifique que su API se niega a inventarlo. No hay validación clínica ni regresión de sistemas compartidos.

## 15. Conclusiones de viabilidad

**Demostrado:** ejecución offline, métricas anteriores y comparación bajo un origen fijo. **Estimaciones:** bandas empíricas nominales del 90%. **Supuestos:** patrones históricos relevantes y disponibilidad del histórico. **Limitaciones:** síntesis, escasez, extrapolación y dependencia. **Pendiente:** K2, criterio financiero y aceptación de PSI/MSE del curso. Viabilidad de negocio **UNDETERMINED**; DoD completa **BLOCKED**. Una métrica favorable no cambia esa conclusión.

## 16. Recomendaciones

Obtener fórmula K2 y umbrales de Finanzas; revisar resultados por horizonte y cobertura. Para una fase real se necesitaría histórico financiero original aprobado y nueva evaluación independiente. Cualquier nuevo diseño se valida internamente y con un nuevo holdout, sin optimizar retrospectivamente 2024–2025. Sin permisos de commit/push/PR, piloto o despliegue.
