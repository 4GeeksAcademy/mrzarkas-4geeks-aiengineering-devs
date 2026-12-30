# Matriz de trazabilidad

Enunciado → requisito EARS → diseño → tarea → test → evidencia. La tabla de diseño original se conserva. Estado actual y evidencia ejecutada en el checklist:62 pruebas ML y notebookPASS; K2/TST012 verificados bajo supuesto del propietario;159 de regresión es histórica. No confundir la tabla de evidencia esperada con resultados históricos.

| Enunciado/fuente | Requisito | Diseño | Tarea | Test/verificación | Evidencia esperada |
|---|---|---|---|---|---|
| O§2; A | SFM-GIT-001 | D0 | TASK-001 | DOC-001 | Nombre exacto antes de crear documentos; baseline registrado. |
| O§2; A | SFM-GIT-002 | D0 | TASK-001 | DOC-001 | No stash/reset/traslado; autorización de esta sesión y tres hashes intactos. |
| O§2 | SFM-GIT-003 | D0 | TASK-001 | DOC-001 | main no divergente, pull ff-only y SHA completo verificables. |
| O§7; B§2 | SFM-DAT-001 | D1 | TASK-003 | TST-015 | Ruta registrada; ninguna sustitución por copia ni generación sintética para evaluar. |
| O§7–8; B§2 | SFM-DAT-002 | D1 | TASK-003 | TST-017 | Cinco columnas, tipos, clave month/region, finitud y periodicidad verificados. |
| O§7; A; R04 | SFM-DAT-003 | D1 | TASK-003 | TST-015 | SHA-256 antes/después igual al contrato; transformaciones fuera de raw. |
| B§2; O§7 | SFM-DAT-004 | D1 | TASK-003 | TST-017 | 120 objetivos mensuales; region constante no entra como predictor. |
| O§8 | SFM-DAT-005 | D1 | TASK-003 | TST-017 | Caso sintético inválido produce error de contrato sin entrenamiento. |
| O§8,10; B§5 | SFM-DAT-006 | D1 | TASK-003 | TST-017 | Calendario mensual 2016–2025 exacto; duplicado/gap bloquea. |
| O§8 | SFM-DAT-007 | D1 | TASK-003 | TST-017 | Permutación de entrada produce misma secuencia y resultados. |
| O§9 | SFM-DAT-008 | D1 | TASK-004 | TST-018 | Histórico completo sólo en informe de integridad; distribución, tendencia, extremos, correlaciones y estacionalidad decisorias sólo 2016–2023. |
| O§8.2 | SFM-PRE-001 | D2 | TASK-005 | TST-008 | Fechas/target ausentes bloquean; numérico predictor usa mediana training sólo si se habilita; categórico usa sentinel sin aprendizaje. |
| O§8,11 | SFM-PRE-002 | D2 | TASK-005 | TST-004 | Spy de fit y perturbación del futuro no cambian parámetros training/fold. |
| O§8.3 | SFM-PRE-003 | D2 | TASK-005 | TST-004 | Random Forest sin escalado; cualquier excepción exige justificación y fit causal. |
| O§8–9 | SFM-PRE-004 | D2 | TASK-004 | TST-018 | Regla training registrada; ninguna poda de errores test. |
| O§9,11; B§6 | SFM-FEA-001 | D2 | TASK-006 | TST-005 | Mes seno/coseno, índice temporal y trimestre son independientes de targets futuros. |
| O§11; B§6 | SFM-FEA-002 | D2 | TASK-006 | TST-005 | Lags 1/12 y rolling 3/12 usan como máximo t-1; no ventanas centradas. |
| O§8,11 | SFM-FEA-003 | D2 | TASK-006 | TST-008 | Máximo 12 primeros meses; test conserva 24 filas; denominador métrico intacto. |
| O§10; B§4,6 | SFM-SPL-001 | D2 | TASK-005 | TST-001 | 96 meses antes de warm-up; split por fecha con corte exclusivo 2024-01-01. |
| O§10; B§4,6 | SFM-SPL-002 | D2 | TASK-005 | TST-002; TST-003 | 24 meses, sin solapamiento y train.max < test.min. |
| O§10 | SFM-SPL-003 | D2 | TASK-005 | TST-001; TST-002 | Ningún shuffle/train_test_split aleatorio o ajuste de límites por métricas. |
| O§11 | SFM-LEA-001 | D2 | TASK-007 | TST-006 | Lista positiva de features; no target ni alias de objetivo. |
| O§11; B§2 | SFM-LEA-002 | D2 | TASK-007 | TST-006; TST-016 | visits_count y avg_revenue_per_visit_usd contemporáneos excluidos; ninguna estimación usando holdout. |
| O§11 | SFM-LEA-003 | D3 | TASK-009 | TST-016 | Buffer recursivo añade predicciones; cambiar y_test no cambia y_hat ni intervalos. |
| O§9–14 | SFM-LEA-004 | D3 | TASK-010 | TST-018 | APIs de tuning sólo reciben training; manifest de fold sin fechas 2024–2025. |
| O§11 | SFM-LEA-005 | D3 | TASK-009 | TST-016 | Tabla/título separados; no sustituye resultado principal ni usa observaciones futuras en él. |
| O§12; B§4 | SFM-BAS-001 | D3 | TASK-008 | TST-019 | 2024 repite 2023 y 2025 repite predicciones 2024; misma lógica en folds. |
| O§12 | SFM-BAS-002 | D3 | TASK-013 | TST-019 | Mismo vector observado, horizonte y métricas; no elegir baseline con test. |
| O§13; B§6 | SFM-MOD-001 | D3 | TASK-010 | TST-007 | ADR documentado; propuesta RF sin afirmar precisión antes de experimentos. |
| O§13 | SFM-MOD-002 | D3 | TASK-010 | DOC-002 | Volumen, interpretabilidad, precisión, overfit, ajuste, coste, mantenimiento, estacionalidad, extrapolación y Finanzas cubiertos. |
| O§13 | SFM-MOD-003 | D3 | TASK-010 | TST-018 | Curvas training-only y comparación por horizonte; opción de tendencia sólo seleccionada internamente. |
| O§14 | SFM-VAL-001 | D3 | TASK-010 | TST-003; TST-018 | Orígenes y destinos auditables; entrenamiento de cada fold anterior al destino. |
| O§11,14 | SFM-VAL-002 | D3 | TASK-010 | TST-016; TST-018 | No teacher forcing; selección basada en MAE de trayectorias completas, desempate RMSE. |
| O§14–16 | SFM-VAL-003 | D3 | TASK-011 | TST-018; TST-014 | Registro con parámetros, fechas, política de features y cobertura antes de evaluación. |
| O§14 | SFM-REP-001 | D4 | TASK-012 | TST-007 | Dos corridas con mismo entorno/entrada dan mismas predicciones dentro de tolerancia registrada. |
| O§14,20 | SFM-REP-002 | D4 | TASK-012 | TST-020 | Python, versiones, semilla, parámetros, SHA dataset, commit, límites, folds, calibración y métricas en manifest. |
| O§20; A | SFM-REP-003 | D0 | TASK-002 | DOC-002 | Sin pip/pipenv/uv init; modificación de deps sólo con aprobación explícita futura. |
| O§15.1; B§3 | SFM-EVA-001 | D5 | TASK-013 | TST-009 | Σ(y-yhat)^2/n en USD²; caso y=[1,3],p=[2,1] da 2.5. |
| O§15.2 | SFM-EVA-002 | D5 | TASK-014 | TST-010 | Dos PSI nombrados en research; sin optimizar bins con test; ejemplo independiente. |
| B§3,5; O§7,15 | SFM-EVA-003 | D5 | TASK-014 | TST-010 | Sin descomponer 75/25; no etiquetar PSI de ingresos como drift regional. |
| O§15.3; B§3 | SFM-EVA-004 | D5 | TASK-015 | TST-011 | Orden estable, perfect ordering, empates y degenerados probados; no 2*AUC-1. |
| O§15.4; B§6; propietario «supongamos que es R2» | SFM-EVA-005 | D5 | TASK-016 | TST-012; DOC-002 | DEC-001 resuelta por supuesto: K2=R², metadata explícita y casos SSE/SST independientes verificados. |
| O§15.5 | SFM-EVA-006 | D5 | TASK-013 | TST-021 | USD para MAE/RMSE/bias y porcentaje para WAPE; casos degenerados explícitos. |
| O§12,15.5 | SFM-EVA-007 | D5 | TASK-013 | TST-021 | 100*(MAE_baseline-MAE_modelo)/MAE_baseline; cero denominador => N/A. |
| O§15.5 | SFM-EVA-008 | D7 | TASK-022 | DOC-002 | Sin umbral inventado; ninguna viabilidad automática por MSE/R². |
| B§3; O§15.1,15.5; R02 | SFM-EVA-009 | D5 | TASK-013 | TST-021 | RMSE/media y MSE/media² etiquetados distintos; no MSE/media como porcentaje. |
| O§16 | SFM-UNC-001 | D6 | TASK-011 | TST-013 | Residuos históricos por horizonte, nominal 90%, supuestos/soporte y alternativas descritos. |
| O§16 | SFM-UNC-002 | D6 | TASK-011 | TST-014 | Manifiesto origen/destino residual; ningún residuo 2024–2025. |
| O§16 | SFM-UNC-003 | D6 | TASK-017 | TST-014; TST-016 | Modificar y_test sólo afecta métricas de cobertura, no bandas ni predicciones. |
| O§16 | SFM-UNC-004 | D6 | TASK-011 | TST-013 | Compromiso exploratorio anchura/cobertura, no garantía estadística ni SLA financiero. |
| O§16 | SFM-UNC-005 | D6 | TASK-017 | TST-013 | q_h empírico y envelope no decreciente; tamaño muestral y dependencia advertidos. |
| O§16 | SFM-UNC-006 | D6 | TASK-017 | TST-022 | 24 indicadores, grupos h1–6/7–12/13–18/19–24; límites coherentes. |
| O§16 | SFM-UNC-007 | D6 | TASK-022 | DOC-002 | No intervalo de confianza ni dispersión de árboles como garantía; refit final/shift señalados. |
| O§17; B§6 | SFM-VIS-001 | D7 | TASK-018 | TST-023 | Área sombreada, leyenda, fechas, USD, nominal 90%, periodo2024–2025, título y baseline legible. |
| O§17 | SFM-VIS-002 | D7 | TASK-018 | TST-023 | Histórico con corte, residuos temporales/distribución, error por horizonte y comparación baseline; importancia opcional training-only. |
| O§19 | SFM-DOC-001 | D7 | TASK-019 | TST-024 | 18 secciones de plan; ningún split/feature/métrica duplicado; ejecución limpia. |
| O§25 | SFM-DOC-002 | D7 | TASK-022 | DOC-002 | 16 apartados y resultados/estimaciones/supuestos/limitaciones/pendientes separados. |
| O§22–23,29 | SFM-DOC-003 | D0 | TASK-001 | DOC-002; DOC-003 | spec,plan,tasks,research,data-contract,traceability-matrix,validation-checklist; IDs únicos/enlaces válidos. |
| O§21 | SFM-TST-001 | D8 | TASK-020 | TST-001 a TST-016 | TST-001–016 definidos; TST-012 sólo ejecutable tras DEC-001; no confundir pendiente con PASS. |
| O§21 | SFM-TST-002 | D8 | TASK-020 | TST-009 a TST-012; TST-021 | Expectativas numéricas en research; no reusar algoritmo bajo prueba para generar expected. |
| O§21,26; A | SFM-TST-003 | D8 | TASK-021 | TST-025 | Tests ML sin DB/red; regresión sólo en entorno sintético aislado aprobado. |
| O§18; A; Rules04 | SFM-DEL-001 | D0 | TASK-002 | DOC-002 | Sin segunda app/servicio/API, módulos compactos; docs/specs convención actual. |
| A; C; B§1,4 | SFM-DEL-002 | D0 | TASK-021 | DOC-004 | Sin PHI/secretos/integraciones nuevas; no declarar cumplimiento, piloto o producción. |
| O§1,29; A | SFM-DEL-003 | D0 | TASK-001 | DOC-004 | Sin código funcional, tests nuevos, instalaciones, entrenamiento, MemoryBank/Rules/CI/env. |
| O§27; A | SFM-DEL-004 | D8 | TASK-023 | DOC-001 | Estrategia futura documentada, ninguna operación externa inferida. |
| O§29 | SFM-DEL-005 | D0 | TASK-001 | DOC-003 | Resumen verificable distingue implementación verificada, supuesto K2=R² y decisiones externas pendientes. |
| O§26; A | SFM-DEL-006 | D8 | TASK-023 | DOC-002 | DoD individual, revisión validate-delivery, supuesto K2=R² y decisiones externas visibles. |

## Catálogo de pruebas futuras

| ID | Prueba | Prioridad | Método y resultado esperado |
|---|---|---|---|
| TST-001 | Split cronológico8/2 años | P0 | Fechas reales del contrato96/24; permutar entrada, mismo split. |
| TST-002 | Sin solapamiento temporal | P0 | Intersección vacía; fechas train estrictamente anteriores. |
| TST-003 | Sin registros test en entrenamiento | P0 | Instrumentar fit y fold IDs; ninguna fecha2024–2025. |
| TST-004 | Transformaciones fit sólo training | P0 | Spy fit/transform; cambiar futuro no altera parámetros training. |
| TST-005 | Sin futuro en features | P0 | Fixtures secuenciales, lag/rolling exactos y máxima dependencia t-1. |
| TST-006 | Sin target leakage | P0 | Lista positiva y rechazo target/visitas/promedio contemporáneos. |
| TST-007 | Predicción reproducible | P1 | Dos ejecuciones con semilla y versiones iguales; misma predicción con atol1e-8/rtol1e-10. |
| TST-008 | Nulos por tipo y warm-up | P1 | Fecha/target nulos bloquean, numérico predictor mediana training, categoria sentinel, warm-up de 12 meses. |
| TST-009 | MSE correcto | P1 | Caso manual MSE 2.5 de research; nulos y shape inválidos rechazan. |
| TST-010 | PSI correcto | P1 | p=q0; caso0.25ln3; bins fijos, cero/overflow/bordes; regional N/A. |
| TST-011 | Gini correcto | P1 | y1,2,3 ranking perfecto1/inverso−1/constante0; negativo/total 0/denominador 0 controlados. |
| TST-012 | K2=R² según DEC-001 | P1 | PASS: perfect1/media0/negativos−1.5 y−3/constantesNone, y entradas inválidas; supuesto del propietario explícito. |
| TST-013 | Límites coherentes | P1 | L≤p≤U, rechazo de valores no finitos o anchura negativa; envelope Q no decreciente. |
| TST-014 | Sin test en calibración | P0 | Orígenes/destinos máximo 2023; mutar test no modifica bandas. |
| TST-015 | Integridad original | P0 | Hash fuente antes/después; salida nunca en raw. |
| TST-016 | Forecast24 sin ventas reales futuras | P0 | Perturbar/eliminar targets holdout: mismas24predicciones/bandas, lags año2 predichos. |
| TST-017 | Esquema/periodicidad/tipos | P0 | 120meses completos, tipos/clave/rango; fixtures gap/duplicado/fecha/NaN fallan. |
| TST-018 | Selección interna y EDA sin test | P0 | Objetos tuning/EDA sólo training; registro cronológico24pasos por fold. |
| TST-019 | Baseline seasonal naive24 | P1 | Serie anual manual; segundo año repite valores predichos, no reales test. |
| TST-020 | Manifest reproducible | P1 | Campos manifest completos y comparables, sin secret/env completo. |
| TST-021 | Métricas financieras/degenerados | P1 | Golden MAE1.5/WAPE75/bias−0.5/R²−1.5; denominadores0 explícitos. |
| TST-022 | Cobertura/anchura/fallos | P1 | Golden coverage50%/width1.25/under50%/over0; grupos horizontes consistentes. |
| TST-023 | Figuras estáticas completas | P1 | Datos y labels24 meses, leyendaUSD/90%/baseline/sombra; render y revisión visual. |
| TST-024 | Notebook modular ejecutable | P1 | Kernel limpio,18 secciones, imports pipeline y ninguna lógica duplicada. |
| TST-025 | Regresión offline/alcance | P1 | Integración offline sintética, hash apps/raw/contratos intactos; regresión aislada según deps. |

## Verificaciones de esta fase

| ID | Método | Evidencia/estado |
|---|---|---|
| DOC-001 | Git status/branch/log/remote, pull ff-only y hashes | Rama exacta, baseline completo, tres fuentes preservadas; sin commit/push/PR |
| DOC-002 | Lectura íntegra y revisión contra O/A/B/código | Siete documentos; fuentes, decisiones y criterios específicos |
| DOC-003 | Biblioteca estándar: IDs únicos, refs requisitos/tareas/tests/diseños y enlaces locales | Ejecutar después de generación; registrar resultado en checklist |
| DOC-004 | Revisar todo el contenido nuevo y alcance/hashes | Sólo expediente nuevo, sin código/deps/protegidos/secrets/PHI |

## Cobertura transversal

TASK-020 consolida todas las pruebas obligatorias; TASK-021 aplica SFM-TST-003 y SFM-DEL-002; TASK-023 requiere todas las DoD y SFM-DEL-004/006. Los campos de evidencia son criterios futuros y no resultados ya demostrados. La correspondencia explícita de los 29 apartados y 24 DoD originales está en validation-checklist.md.

## Estado vigente de DEC-001

K2=R² por decisión explícita del propietario para este ejercicio. SFM-EVA-005→D5→TASK-016→TST-012→metrics.k2 y tests.xml de la [corrida actual](../../../data/eval/sales_forecast/20261230T162430355534Z-38f0d23b/metrics.json).62pruebas ML y notebookPASS; las referencias históricas a K2BLOCKED quedan superadas por esta decisión.

## Cierre técnico completo

67 requisitos con disposición individual,29 apartados y24 criterios DoD en [checklist](validation-checklist.md).62 pruebas ML/159 de regresión y notebook final verificados; K2=R² bajo supuesto explícito. Training-only2016–2023 completa SFM-MOD-003. Commits locales autorizados; decisiones externas y publicación no se infieren. [Corrida final](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json).
