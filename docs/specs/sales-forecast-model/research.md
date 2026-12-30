# Investigación, auditoría y decisiones

## Baseline y brechas observadas

Inspección inicial: rama feature/business-performance-pipeline-production, HEAD 9bda52a y tres archivos no rastreados. El enunciado§2 obligó a detener la preparación. El propietario autorizó expresamente conservarlos y crear desde main; no stash/traslado/descartes. Tras pull ff-only, nueva rama desde 48e2fa85c18fa4593170f6ae4602729cae368ce1. Referencias remotas verificadas por pull, no sólo comparación local. La auditoría final usa ese baseline, no los incrementos de la rama anterior.

| Requisito | Estado | Evidencia | Brecha | Acción |
|---|---|---|---|---|
| Contexto y monorepo | EXISTING | C,A,MemoryBank,Rules,README; servicios/uis/data existentes | MemoryBank histórico | Conservar, registrar R01 |
| Rama forecast | EXISTING | git branch --show-current exacto; SHA baseline | Revisión pendiente | Documentar autorización y baseline |
| Dataset principal | EXISTING | CSV de 120 filas mensuales, checksum contrato | Sin seguimiento | Preservar; decisión de versionado |
| Contrato de ventas | PARTIAL | Briefing define esquema; CSV coincide | Sin validador ejecutable | TASK-003 |
| ETL reutilizable | PARTIAL | data/pipelines/business_performance/src, README y pipeline.py | Funciones orientadas a suministros/DB/Prefect | Reusar organización/manifest, no fórmulas/conexiones |
| Modelos RF/XGB, forecast de 24 pasos | MISSING | Búsqueda rg por RandomForest/XGBRegressor/sales_forecast en data/docs y configuración | Ninguno encontrado | TASK-008–012 |
| Preparación/classificación previa | MISSING | Inventario sin notebooks .ipynb | No notebooks reutilizables encontrados | Notebook futuro modular |
| Python/uv | EXISTING | services/central-api/pyproject.toml y uv.lock | No proyecto raíz | Usar proyecto central; R03 |
| pandas/NumPy/pytest | EXISTING | Dependencia pandas y pytest dev; NumPy transitivo; lock | No probar import/compatibilidad ahora | Sync aprobado futuro |
| scikit-learn/matplotlib/Jupyter | MISSING | No entradas en lock central | Dependencias nuevas protegidas | DEC-003 aprobación antes de instalar |
| Tests ML en tests/pipelines | MISSING | tests/ no existe en main; tests backend sí | Ruta existía sólo en rama anterior | Crear sólo tras aprobar SDD |
| Métricas e incertidumbre ML | MISSING | Código de forecasting no encontrado | Diseño sin resultados | TASK-013–017 |
| K2 | BLOCKED | B y O nombran sin fórmula; búsqueda sin definición académica verificable | Semántica ambigua | DEC-001; no alias R² |
| PSI mezcla visitas US/UK | CONFLICT | B§3 vs CSV sólo consolidated | Distribución inexistente | N/A explícito; DEC-005 |
| MSE porcentaje | CONFLICT | B§3 vs unidades USD² | Normalización incorrecta si se divide por USD | R02/DEC-002 |
| Resultados process/eval | EXISTING | README y productos RAG/ETL | No política específica ML | Run local + resultados ligeros aprobados |
| SDD | EXISTING | docs/specs/<feature> en baseline | Propuesta specs/ raíz no usada | Adoptar docs/specs |
| Dashboard/API/deploy ML | NOT APPLICABLE | O§5 exclusiones | Sin autorización | No desarrollar |
| CI/CD | NOT APPLICABLE | .github ausente en inventario; infra/workflows existentes | No workflow ML aprobado | No modificar ni crear CI |

No se ha ejecutado regresión funcional, entrenamiento ni validación de dependencias; EXISTING significa presencia inspeccionada y no cumplimiento conductual del futuro forecast.

## Discrepancias documentales

| ID | Fuentes | Propuesta y consecuencia |
|---|---|---|
| R01 | MemoryBank dice sin API/UI; A/skill describen website ausente; árbol/README actual contiene services/central-api,uis/website | Código/README actual prevalece para estado técnico; no alterar fuentes históricas |
| R02 | B§3 MSE como porcentaje de ingreso promedio; O§15 exige rigor | MSE USD²; RMSE/media % y MSE/media² normalizado; confirmar expectativa académica, nunca MSE/media % |
| R03 | O§3/20 sugieren pyproject y lock raíz; no existen allí | Proyecto central existente con uv; no uv init/proyecto nuevo |
| R04 | O describe dataset real/original; B§4 indica generado con 42 | Original provisto auténtico al ejercicio, pero sintético; no sustituir y no alegar validación financiera real |
| R05 | B§3 PSI mezcla regional; B§5/CSV sólo consolidated y 75/25 sugerido | Sin series regionales no calculable; 75/25 no crea observaciones |
| R06 | B§6 script entrenamiento en scripts; O§18 código pipelines | Adaptador mínimo scripts/train_sales_forecast.py que importa pipeline; no duplicar lógica; ratificación en SDD |
| R07 | O§23 specs/ si falta convención; docs/specs ya existe | Siete documentos en docs/specs, ninguna nueva carpeta specs raíz |

## ADR01 — modelo principal y extrapolación

**Propuesta: RandomForestRegressor** para este ejercicio pequeño y offline. No se conoce todavía su precisión. Una serie de 96 meses deja 84 filas tras lag12; ningún algoritmo complejo compensa esa escasez.

| Criterio | Random Forest | XGBoost |
|---|---|---|
| Volumen | Compatible con muestra pequeña, regularizar hojas | Compatible pero gran flexibilidad frente a pocas filas |
| Interpretabilidad | Importancias/permutación, causalidad no garantizada | Importancias igualmente no causales; más parámetros |
| Precisión esperada | Desconocida hasta validación temporal | Desconocida; no presumir superioridad |
| Overfitting | Limitar depth/min_samples_leaf/max_features | Regularización/shrinkage/early stopping causal necesarios |
| Ajuste | Grid compacto | Mayor espacio de búsqueda |
| Coste | CPU ligero con n_jobs=1 reproducible | CPU ligero aquí, nueva dependencia |
| Mantenimiento | Un estimador sklearn y semilla | Biblioteca adicional/versionado adicional |
| Estacionalidad | Features mes/ciclos/lag12 | Misma necesidad de features |
| Extrapolación | Promedios en hojas no extrapolan crecimiento bien | Boosting tampoco extrapola tendencia automáticamente |
| Finanzas | Baseline/error/bandas explicables con límites | Requiere misma traducción financiera, no garantía extra |

RF directo como candidato inicial. Opcional en validación interna: tendencia lineal en log(revenue) ajustada por fold, RF sobre residuos log y recomposición exp(tendencia+residuo). Requiere prueba de estabilidad y documentar sesgo de retransfomación; no imponer 2/6% del generador. RF sigue siendo el estimador de residuos; confirmar aceptación académica del híbrido si se selecciona. Si no aporta MAE menor en backtests, mantener directo y reportar falta de extrapolación. XGB sólo como experimento separado si beneficio metodológico y dependencia explícitamente aprobados; no ampliar ahora el alcance.

## Estrategias temporales y leakage

Forecast principal **recursivo de 24 pasos**: fit en 2016–2023, calcular features de enero de 2024 con historia disponible, predecir y añadir ese valor al buffer; repetir hasta diciembre de 2025. En el segundo año lag12 usa predicciones del primer año, incluyendo baseline. Cambiar las ventas futuras reales no cambia predicciones ni intervalos. Calendario futuro conocido no es fuga. visits_count/avg_revenue_per_visit_usd del mes objetivo son desconocidos y aproximadamente reconstruyen revenue: excluidos; no entrenar modelos exógenos adicionales por inferencia.

Walk-forward de un paso podría añadir reales al llegar cada mes y mide otro proceso operativo; opcional y separado, no evidencia de forecast de 24 pasos. Modelo directo por horizonte requeriría 24 modelos con aún menos datos; descartado. Split aleatorio, medias centradas, rolling antes del shift, selección/fit usando test y teacher forcing están prohibidos.

Backtests propuestos: selección con orígenes 2017-12 y 2018-12. Cada origen predice 24 meses y sus destinos terminan en 2019-12 y 2020-12, respectivamente. Los ajustes contienen 24 y 36 meses históricos; tras excluir el warm-up de 12 meses quedan sólo 12 y 24 ejemplos supervisados. Este soporte débil se debe reportar. La configuración y las features se congelan antes de calibrar.

La calibración usa los 13 orígenes mensuales de 2020-12 a 2021-12; cada uno predice 24 pasos, con destino máximo 2023-12. Los residuos de calibración no se utilizan para seleccionar hiperparámetros. Cada refit usa exclusivamente la historia de su origen; el ajuste final dispone de 96 meses originales. Los 13 orígenes se solapan y no son muestras independientes. Se usa un splitter explícito por fechas que reproduce el horizonte, en lugar de TimeSeriesSplit de filas con horizonte corto. Si el soporte de selección resulta insuficiente, se puede ratificar RF con configuración prefijada y dedicar los backtests a calibración; esa decisión se toma y documenta antes de abrir el test.

## Evaluación: fórmulas y casos independientes

Para n=24, y real, p predicho, e=p-y:

- MSE=Σe²/n, USD²; RMSE=√MSE USD; MAE=Σ|e|/n USD. MSE penaliza extremos y depende de escala; no informa sesgo, cobertura, mejora, estacionalidad ni tolerancia financiera.
- WAPE=100Σ|e|/Σ|y|, N/A si denominador 0. MAPE=100mean(|e/y|) sólo y≠0; datos actuales positivos, si algún cero futuro no omitirlo silenciosamente (reportar N/A y cantidad). R²=1−Σe²/Σ(y−mean(y))², N/A si varianza 0; no es K2. Bias=mean(p−y) USD, positivo sobreestima.
- Mejora MAE=100*(MAE_baseline−MAE_RF)/MAE_baseline; cero baseline=>N/A. MSE/media² es normalización cuadrática adimensional (100*MSE/media²), **no** error porcentual medio; NRMSE%=100*RMSE/media(y) es comprensible. Usar NRMSE/WAPE para Finanzas y confirmar B§3.
- Golden MSE: y=[1,3],p=[2,1] => e=[1,-2], MSE 2.5, MAE 1.5, RMSE √2.5, WAPE 75%, MAPE 250/3%=83.333…%, bias −0.5, R² −1.5. Unidades de fixture sintéticas; no resultados HealthCore.

### PSI

Definición: PSI=Σ(q_i−p_i)ln(q_i/p_i). Referencia bins: quintiles de revenue **training 2016–2023**, cinco bins por muestra pequeña; cortar en cuantiles 0.2/0.4/0.6/0.8, eliminar bordes duplicados y extremos −∞,+∞. Intervalos izquierda abierta/derecha cerrada, política fija. Si training constante, un bin y diagnóstico degenerado; no afirmar estabilidad útil. Proporciones crudas por bin, suavizar max(prop,ε) con ε=1e−6 y **renormalizar** cada vector antes de log. Documentar k efectivo y poblaciones.

1. `PSI_revenue_train_vs_test`: referencia valores training, evaluada reales test. Drift marginal de ingresos, no mezcla regional.
2. `PSI_revenue_actual_vs_predicted_test`: referencia reales test y evaluada predichos test, con los mismos bins fijados training; diagnóstico distributivo post-evaluación, sin recalibrar/seleccionar. No mide error individual y puede ser 0 con orden temporal incorrecto.

Caso sin suavizado activo p=[0.5,0.5],q=[0.25,0.75] => PSI=0.25ln3≈0.274653. p=q=>0. Probar cero/overflow/bordes/duplicados. Umbrales 0.1/0.25 son heurísticas externas si se mencionan, no criterios HealthCore; no usarlos para aprobar negocio. PSI mezcla visitas US/UK=N/A porque no hay datos regionales.

### Gini

Propuesta **Gini normalizado de ordenación de regresión**, no Gini de desigualdad ni clasificación. Para un orden π descendente por score, con desempate cronológico estable, C_i=Σ_{j≤i}y_{π_j}/Σy y G(y,score)=(Σ_i C_i−(n+1)/2)/n. G_norm=G(y,p)/G(y,y), orden perfecto descendente de y con mismo desempate. y finito no negativo, suma > 0, n >= 2; negativos/nulos invalidan, todos ceros o G(y,y)=0=>N/A. Predicciones finitas, empates estables; si todos los scores empatan reportar score 0 y sin capacidad de ordenación para evitar artefacto cronológico. Con y=[1,2,3], ranking perfecto G=1/9 y G_norm=1; ranking inverso −1; scores constantes 0. Para otros empates el orden temporal determinista se declara y limita interpretación. Rango normalizado de −1 a 1 bajo estos supuestos. No 2*AUC−1. Gini alto indica ordenación relativa, no exactitud de importes, anomalías ni distinción automática de temporada baja frente a caída atípica. La variante de curso, si se aporta, prevalece cuando sea compatible.

### K2 — interpretación específica del ejercicio

Inicialmente O§15.4/B sólo nombraban K2 sin fórmula. El propietario posteriormente indicó «supongamos que es R2». DEC-001 queda **RESOLVED_BY_USER_ASSUMPTION**: se adopta R²=1−Σ(y−p)²/Σ(y−mean(y))². No es confirmación académica ni el score bayesiano K2.

`k2_score` reutiliza el cálculo existente de R²; `metrics.k2` guarda nombre canónico, supuesto, valor del modelo y baseline. Rango: máximo1, negativos posibles; varianza real cero o una observación => None, no un score fabricado. TST-012 tiene resultados independientes: y1,2,3/p1,2,3 =>1; y1,2,3/p2,2,2 =>0; y1,3/p2,1 =>−1.5; y1,2,3/p3,2,1 =>−3; datos constantes/un solo valor =>None; entradas no finitas o incompatibles =>error.

La auditoría inicial y revisiones anteriores siguen describiendo su momento histórico; el bloqueo K2 ya no aplica a la implementación actual bajo este supuesto. Las decisiones de Finanzas, aceptación del curso y autorización Git permanecen diferenciadas.

## ADR02 — incertidumbre empírica por horizonte

| Método | Evaluación |
|---|---|
| Bootstrap iid | No respeta dependencia temporal; bloques posibles pero escasez y coste |
| Dispersión de árboles | Variación entre estimadores, no toda incertidumbre predictiva; no cobertura del 90% |
| Quantile regression | Compatible como cambio de estimador/residuos pero requiere calibración y datos; amplía alcance |
| Residuos históricos por horizonte | Compatible con RF, claro, reproducible; soporte pequeño/dependiente |
| Conformal temporal | Requiere supuestos/calibración temporal adecuados; no garantía exchangeable para esta serie creciente |

Seleccionar **intervalos empíricos de residuos absolutos por horizonte** de los 13 orígenes internos congelados. Para h=1…24, ordenar |y_{o+h}−p_{o,h}| y tomar orden ceil(0.90*n_h) (quantil empírico nearest-rank, sin interpolación). Registrar n_h=13, orígenes, errores y ancho bruto; envelope Q_h=max_{j≤h}q_j evita estrechamiento engañoso al aumentar horizonte. L_h=max(0,p_h−Q_h), U_h=max(L_h,p_h+Q_h) con p_h no negativo (RF directo sobre targets positivos; híbrido exp positivo). El piso 0 no transforma entrenamiento y se evalúa como parte de la política congelada. Predicción negativa o no finita bloquea el run, no recorte oportunista.

Nominal 90% como compromiso exploratorio con Finanzas entre amplitud y cobertura, **no SLA**. No garantía del 90% finita: residuos temporales dependientes/solapados, pequeño soporte, régimen sintético, refit final y crecimiento pueden alterar distribución; no llamar confianza ni conformal garantizado. Si las bandas son amplias o infracubren, comunicar inviabilidad de confianza actual, sin reajustar con holdout. Intervalos del 95% son alternativa futura ratificada antes de un nuevo holdout, no selección retrospectiva.

Evaluar coverage=mean(L≤y≤U), width=mean(U−L)USD, underprediction=mean(y>U), overprediction=mean(y<L); cobertura y anchura por h y grupos 1–6/7–12/13–18/19–24. Un único valor por h no estima bien cobertura por horizonte; grupos tienen 6 observaciones y correlación. Golden y=[1,3], L=[0,2], U=[2,2.5]=>coverage 50%, anchura 1.25 USD, underprediction 50%, overprediction 0%. Probar monotonicidad Q, L≤p≤U y ausencia test en calibración.

## Registro de decisiones

| ID | Prioridad | Estado/responsable | Alternativas, recomendación y consecuencia |
|---|---|---|---|
| DEC-001 | P0 para DoD; tarea P1 | RESOLVED_BY_USER_ASSUMPTION / propietario | «supongamos que es R2»: K2=R² para el ejercicio; TST-012 verificado; sin confirmación académica atribuida |
| DEC-002 | P1 evaluación | OPEN / académico y Tom | Ratificar NRMSE% + MSE en USD² o MSE/media²; mantener distinción dimensional |
| DEC-003 | P0 antes de deps | OPEN / desarrollador | Aprobar sklearn/matplotlib/NumPy directo y Jupyter dev en proyecto central; no instalar ahora |
| DEC-004 | P1 decisión de viabilidad | OPEN / Finanzas | Definir tolerancia USD/% y riesgos por horizonte; sin umbral inventado |
| DEC-005 | P1 aceptación PSI | OPEN / académico/Tom | Aceptar PSI de ingresos y regional N/A; alternativa datos regionales originales aprobados, nunca 75/25 fabricado |
| DEC-006 | P1 selección | PROPOSED / desarrollador-académico | RF directo; híbrido sólo si mejora backtests y aceptación; XGB opt-in separado |
| DEC-007 | P1 calibración | PROPOSED / Tom/técnico | Ratificar 90% empírico y pequeño soporte; si insuficiente reportar limitación, no usar test para recalibrar |
| DEC-008 | P2 entrega | OPEN / desarrollador | Versionar fuentes originales y resultados ligeros si autorizado; modelos/binaries locales por defecto |

Aprobación del SDD (TASK-001) es condición previa explícita de O§29. Ninguna decisión menor exige interrumpir diseño; todas quedan trazadas a su fase. La revisión real de Cumplimiento sólo sería requerida al cambiar el alcance sensible definido por A, no hay permiso de hacerlo aquí.


## Decisiones y brechas tras implementación — 2026-12-30

DEC003 resuelta por autorización expresa del propietario; TASK001/002 completadas para preparación. DEC006: RF directo ratificado por aprobación del SDD; híbrido/XGB optativos no seleccionados. DEC007: nominal 90% aplicado como diseño técnico aprobado, sin aprobación financiera ni garantía inferida. DEC001 abierta; pregunta de definición enviada al propietario. DEC002/005 siguen abiertas para aceptación del curso; implementación usa denominaciones dimensionales rigurosas y regionalN/A. DEC004 abierta, sin criterio de viabilidad inventado; DEC008 abierta para versionado/publicación, no se hizo Git externo.

Las brechas MISSING de carga, forecast, métricas, incertidumbre, figuras/notebook/tests e informe tienen ahora evidencia técnica local. No se modifica su matriz de auditoría inicial, que describe correctamente el baseline. RF obtiene MAE165691.6400USD/WAPE 4.9215%, baselineMAE206632.5242USD, mejora19.8134%; bandas cubren21/24=87.5% frente a nominal 90%. Estos resultados son del original sintético, no una aceptación real de negocio. El Gini0.9087 no elimina errores grandes; el último bloque de seis meses tiene WAPE6.384%, frente a3.591% del bloque7–12. No es razón para retocar el test ni afirmar tendencia estadística con sólo seis observaciones por bloque.

## Resultados tras resolver DEC-001

K2/R² modelo: 0.6694055180529339; baseline: 0.5345724566602904. 62 pruebas ML pasan sin skips. Ningún algoritmo/parámetro/banda se seleccionó de nuevo por los resultados del holdout; las predicciones congeladas coinciden con las corridas históricas. La equivalencia es una decisión del propietario limitada al ejercicio.


## Disposición final de decisiones

DEC001: resuelta por supuesto explícito K2=R². DEC003: dependencias autorizadas y verificadas sin cambiar versiones existentes. DEC006/007: RF directo y nominal 90% aplicados según el SDD aprobado, sin híbrido/XGB optativo o garantía inferida. DEC008: autorización de commits locales; conservar fuentes y cuatro corridas para trazabilidad, sin modelos binarios/caches. DEC002/005: tratamiento técnico correcto documentado (MSE en USD²+NRMSE%, PSI ingresos y regionalN/A); aceptación académica pendiente, sin atribuirla al cierre del propietario. DEC004: umbrales de negocio desconocidos y viabilidadUNDETERMINED. Ninguna decisión externa se inventa para marcarPASS.

La gráfica de entrenamiento muestra tendencia y medias mensuales sólo 2016–2023. Es diagnóstico descriptivo, no análisis causal o ajuste del modelo con holdout. La evidencia final conserva exactamente las predicciones y métricas anteriores.
