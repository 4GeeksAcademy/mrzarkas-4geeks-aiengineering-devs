# HealthCore — Sales Forecast Report

Ejecución final: `20261230T164152722341Z-79d09510`. [Métricas](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/metrics.json) · [Manifiesto](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/manifest.json) · [Predicciones](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/predictions.csv).

## 1. Executive Summary

Forecast fijo de 24 meses sobre el dataset sintético original. Random Forest: MAE **165,691.64 USD**, WAPE **4.92%**. Mejora de MAE frente a seasonal naive: **19.81%**. Cobertura empírica: **87.50%**, nominal 90%. Interpretación aprobada para este ejercicio: **K2=R²**, valor **0.6694** (DEC-001, supuesto del propietario). Estos resultados no autorizan producción ni demuestran viabilidad financiera real.

## 2. Objetivo de negocio

Evaluar si el histórico permite anticipar ingresos y con qué error/riesgo antes de invertir en un dashboard. Tom Callahan y Sandra Okonkwo deben definir tolerancias; ningún umbral se ha inventado.

## 3. Dataset utilizado

data/raw/healthcore_sales.csv: 120 meses consolidated, USD, sintético determinista según briefing. SHA-256: `bb4dd5128049d7efdaccac4c3cd1d166b2e1fe56bcaca0bd9a4084b01345be7c`. Sin pacientes, datos clínicos ni desagregación regional. El CSV permanece inalterado.

## 4. Periodos de entrenamiento y prueba

2016-01 a 2023-12: 96 meses de desarrollo, 84 ejemplos tras warm-up12. Holdout independiente 2024-01 a 2025-12: 24 meses. Origen fijo2023-12; ninguna venta real posterior alimenta el forecast.

## 5. Algoritmo seleccionado

RandomForestRegressor directo sobre ingresos positivos con features causales de calendario, lag1/12 y medias pasadas3/12. Sin escalado y sin visitas/ingreso medio contemporáneos. No se ha implementado el híbrido de tendencia ni XGBoost optativo.

## 6. Justificación de selección

Cuatro configuraciones RF, dos backtests de horizonte24 íntegros, con orígenes2017-12/2018-12; selección por MAE y desempate RMSE/complejidad. No se usó holdout ni calibración para elegir. Soporte muy pequeño: sólo12/24 ejemplos en esos ajustes; precisión del ganador no garantiza optimalidad. RF evita una dependencia XGB adicional; ambas familias tienen límites de extrapolación.

## 7. Configuración y reproducibilidad

Configuración: `{"max_depth": 6, "max_features": 1.0, "min_samples_leaf": 2, "n_estimators": 200, "n_jobs": 1, "random_state": 42}`. Python 3.12.11; versiones, features, semilla 42, commit y hashes en manifest.json. Configuración/predicciones/bandas se congelaron antes de scoring. Sin reentrenamiento automático, API, DB o servicios externos.

## 8. Baseline

Seasonal naive12 desde el mismo origen: 2024 repite2023 y 2025 repite los valores predichos para2024. MAE **206,632.52 USD**, WAPE **6.14%**. Misma disponibilidad y fechas que RF.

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

MSE en USD²; MAE/RMSE/bias en USD; WAPE/MAPE/NRMSE en %. NRMSE=100·RMSE/media real; MSE/media² es una normalización cuadrática distinta. Normalized Gini RF: 0.9087; mide ranking, no exactitud monetaria ni anomalías. PSI training/test de ingresos: 6.0768; PSI reales/predichos test: 0.0190. Cinco bins de training con epsilon1e-6 renormalizado; no son métricas de error individual. PSI visitas regionales no calculable; no se fabricó75/25. K2=R² por supuesto explícito del propietario (DEC-001): **0.6694**. Se conserva el nombre canónico r_squared y la procedencia del alias; no es el K2 de redes bayesianas.

## 10. Incertidumbre

Intervalos empíricos nominales90% con residuos absolutos por horizonte de13 orígenes2020-12…2021-12, destinos máximo2023-12. Quantil nearest-rank y envelope no decreciente; límite inferior >=0. Cobertura **87.50%**; anchura media **685,647.53 USD**; infrapredicción **4.17%**; sobrepredicción **8.33%**. Detalle por h/grupos6 en metrics.json. Dependencia solapada y refit final impiden garantizar90%; no son intervalos de confianza.

## 11. Visualizaciones

![Reales, forecast y bandas](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/figures/forecast.png)

![Historia y split](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/figures/history.png)

![Tendencia y estacionalidad exclusivas del entrenamiento](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/figures/training.png)

![Residuos temporales y distribución](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/figures/residuals.png)

![Error y anchura por horizonte](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/figures/horizon.png)

Figuras estáticas con USD, fechas, leyenda y nominal. SVG disponibles junto a PNG. Sin dashboard.

## 12. Evidencia de ausencia de leakage

APIs de fit/selección/calibración reciben sólo training; fit_dates termina2023-12. Features se construyen con buffers anteriores al destino; el año2 usa predicciones del año1. predictions-frozen.csv y su SHA se escriben antes de incorporar actual_usd. Residuos de calibración y sus fechas están en calibration-residuals.csv. Tests de perturbación del futuro, spies de fit y checksum verifican el contrato; ver validation.json para pruebas ejecutadas, sin asumirlas por este informe.

## 13. Limitaciones

Serie sintética; sólo96 meses para desarrollo y24 para scoring. Árboles directos no extrapolan bien crecimiento; errores y cobertura pueden empeorar en horizontes largos. Folds pequeños, residuos dependientes y falta de series regionales limitan inferencia. No se ajustó el modelo después de observar test. Gini no detecta automáticamente caídas atípicas.

## 14. Pruebas y verificación

Cierre técnico local: **62 pruebas de forecasting y159 de regresión pasan, sin skips**; notebook18 secciones/15 celdas ejecutadas sin errores, con métricas y predicciones idénticas al CLI. Ver [validation.json](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json), [tests.xml](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/tests.xml) y [regression.xml](../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/regression.xml). El pipeline no afirma que pytest haya pasado por generar este reporte. TST-012 verifica la interpretación K2=R² con casos de SSE/SST calculados independientemente, negativos, observaciones constantes y entradas inválidas. La equivalencia se adopta como supuesto del ejercicio, no como confirmación académica. No hay validación clínica ni regresión de sistemas compartidos.

## 15. Conclusiones de viabilidad

**Demostrado:** ejecución offline, métricas anteriores y comparación bajo un origen fijo. **Estimaciones:** bandas empíricas nominales90%. **Supuestos:** patrones históricos relevantes y disponibilidad del histórico. **Limitaciones:** síntesis, escasez, extrapolación y dependencia. **Decisión adoptada:** K2=R² para este ejercicio. **Pendiente:** criterio financiero, aceptación de PSI/MSE del curso y entrega Git autorizada. Viabilidad de negocio **UNDETERMINED**; resolver K2 no concede aprobación financiera o de producción. Una métrica favorable no cambia esa conclusión.

## 16. Recomendaciones

Mantener explícito el supuesto K2=R² y obtener umbrales de Finanzas; revisar resultados por horizonte y cobertura. Para una fase real se necesitaría histórico financiero original aprobado y nueva evaluación independiente. Cualquier nuevo diseño se valida internamente y con un nuevo holdout, sin optimizar retrospectivamente2024–2025. Sin permisos de commit/push/PR, piloto o despliegue.


Cierre autorizado: el propietario indicó «cierra y haz los commits». Se prepara la entrega técnica local; no se infieren aceptación académica, umbrales financieros, push, PR o despliegue. La curva exclusiva de entrenamiento 2016–2023 completa el diagnóstico previsto y no cambia las predicciones.

Código exacto de la corrida final registrado en commit `6d72b34f323a5cf8afc125805212e1f4e17efdea`; pruebas/notebook en `62a469432cb9549ec11f5e2531dc85ba0e606673`. Los hashes del código y CSV comprometidos coinciden con el manifiesto de ejecución. El baseline/dirty status del manifiesto conservan su procedencia original; no se han reescrito.
