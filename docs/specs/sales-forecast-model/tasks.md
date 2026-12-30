# Tareas de implementación y estado verificable

Estado global: **Cierre técnico local PASS; commits por responsabilidad registrados**. El comienzo y las dependencias fueron aprobados expresamente. Se conservan las tareas y criterios originales; los estados siguientes distinguen código ejecutado, aceptaciones académicas pendientes y autorización Git. TASK-016/TST-012 ahora están completos bajo la decisión posterior «supongamos que es R2».

## TASK-001 — Preparar y revisar SDD y baseline

- Prioridad: P0.
- Requisitos asociados: SFM-GIT-001, SFM-GIT-002, SFM-GIT-003, SFM-DOC-003, SFM-DEL-003, SFM-DEL-005.
- Dependencias: Ninguna.
- Ficheros afectados propuestos: docs/specs/sales-forecast-model/*.md.
- Criterios de aceptación: Siete documentos consistentes, rama/baseline y autorización conservados.
- Pruebas/verificación: DOC-001 a DOC-004.
- Estado actual: DONE — aprobación SDD y baseline registrados.
- Evidencia esperada: Expediente revisable y aprobación explícita posterior.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-002 — Ratificar alcance de dependencias y estructura

- Prioridad: P0.
- Requisitos asociados: SFM-REP-003, SFM-DEL-001.
- Dependencias: TASK-001.
- Ficheros afectados propuestos: services/central-api/{pyproject.toml,uv.lock}; data/pipelines/sales_forecast/README{,.es}.md.
- Criterios de aceptación: Aprobación explícita de nuevas deps y ubicación; sin proyecto independiente.
- Pruebas/verificación: DOC-002.
- Estado actual: DONE — dependencias autorizadas; lock existente preservado.
- Evidencia esperada: Diff de deps mínimo y lock compatible Python 3.12.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-003 — Implementar carga y contrato inmutable

- Prioridad: P0.
- Requisitos asociados: SFM-DAT-001, SFM-DAT-002, SFM-DAT-003, SFM-DAT-004, SFM-DAT-005, SFM-DAT-006, SFM-DAT-007.
- Dependencias: TASK-002.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/dataset.py; tests/pipelines/sales_forecast/test_dataset.py.
- Criterios de aceptación: Validar CSV original y checksum; rechazar gaps, duplicados y errores.
- Pruebas/verificación: TST-015; TST-017.
- Estado actual: DONE — TST015/017 y fuente original.
- Evidencia esperada: Informe de contrato con fechas y hashes.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-004 — Analizar training y documentar calidad

- Prioridad: P1.
- Requisitos asociados: SFM-DAT-008, SFM-PRE-004.
- Dependencias: TASK-003.
- Ficheros afectados propuestos: notebooks/sales_forecast.ipynb; data/eval/sales_forecast/<run>/eda.*.
- Criterios de aceptación: Tendencia/estacionalidad/correlaciones/extremos sólo training.
- Pruebas/verificación: TST-018.
- Estado actual: DONE — eda-training.json, sólo 2016–2023.
- Evidencia esperada: EDA separado de integridad completa.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-005 — Implementar split y política de preparación

- Prioridad: P0.
- Requisitos asociados: SFM-PRE-001, SFM-PRE-002, SFM-PRE-003, SFM-SPL-001, SFM-SPL-002, SFM-SPL-003.
- Dependencias: TASK-003.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/dataset.py; tests/pipelines/sales_forecast/test_split.py.
- Criterios de aceptación: 96/24 por fecha; imputadores sólo fit training; sin target imputado.
- Pruebas/verificación: TST-001 a TST-004; TST-008.
- Estado actual: DONE — split96/24 y fit exclusivo training.
- Evidencia esperada: Límites y registro fit.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-006 — Implementar features causales compactas

- Prioridad: P0.
- Requisitos asociados: SFM-FEA-001, SFM-FEA-002, SFM-FEA-003.
- Dependencias: TASK-005.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/features.py; tests/pipelines/sales_forecast/test_features.py.
- Criterios de aceptación: Calendario, lag1/12, rolling3/12 sólo pasado; warm-up de 12 meses explícito.
- Pruebas/verificación: TST-005; TST-008.
- Estado actual: DONE — TST005/008,84 ejemplos tras warm-up.
- Evidencia esperada: Fixtures de causalidad por timestamp.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-007 — Cerrar auditoría anti-leakage

- Prioridad: P0.
- Requisitos asociados: SFM-LEA-001, SFM-LEA-002.
- Dependencias: TASK-006.
- Ficheros afectados propuestos: tests/pipelines/sales_forecast/test_leakage.py.
- Criterios de aceptación: Lista positiva; excluir contemporáneos; perturbación futuro invariante.
- Pruebas/verificación: TST-006; TST-016; TST-018.
- Estado actual: DONE — TST006/016/018 y lista positiva.
- Evidencia esperada: Tabla disponibilidad y tests metamórficos.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-008 — Implementar baseline estacional fijo

- Prioridad: P1.
- Requisitos asociados: SFM-BAS-001.
- Dependencias: TASK-005.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/forecast.py; tests/pipelines/sales_forecast/test_baseline.py.
- Criterios de aceptación: Periodo 12, forecast de 24 pasos recursivo, sin test para segundo año.
- Pruebas/verificación: TST-019.
- Estado actual: DONE — seasonal naive24 con segundo año predicho.
- Evidencia esperada: Predicciones baseline y casos manuales.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-009 — Implementar motor recursivo común

- Prioridad: P0.
- Requisitos asociados: SFM-LEA-003, SFM-LEA-005.
- Dependencias: TASK-006, TASK-007.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/forecast.py; tests/pipelines/sales_forecast/test_forecast.py.
- Criterios de aceptación: 24 pasos, sólo buffer training/predicho, walk-forward separado si se solicita.
- Pruebas/verificación: TST-016.
- Estado actual: DONE — recursión24 causal; walk-forward opcional no habilitado.
- Evidencia esperada: Hash predicciones estable al perturbar y_test.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-010 — Seleccionar RF mediante backtests internos

- Prioridad: P1.
- Requisitos asociados: SFM-LEA-004, SFM-MOD-001, SFM-MOD-002, SFM-MOD-003, SFM-VAL-001, SFM-VAL-002.
- Dependencias: TASK-004, TASK-008, TASK-009.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/forecast.py; data/eval/sales_forecast/<run>/selection.json.
- Criterios de aceptación: Grid pequeño, 24 pasos, parámetros congelados antes de calibración/test; ADR de extrapolación.
- Pruebas/verificación: TST-018; DOC-002.
- Estado actual: DONE — cuatro configs/dos orígenes; RF directo, no híbrido optativo.
- Evidencia esperada: Scores por origen y decisión RF; XGB sólo aprobación separada.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-011 — Calibrar incertidumbre histórica

- Prioridad: P0.
- Requisitos asociados: SFM-VAL-003, SFM-UNC-001, SFM-UNC-002, SFM-UNC-004.
- Dependencias: TASK-010.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/uncertainty.py; tests/pipelines/sales_forecast/test_uncertainty.py.
- Criterios de aceptación: Orígenes/destinos sólo training; q_h y soporte reproducibles.
- Pruebas/verificación: TST-013; TST-014.
- Estado actual: DONE —13 orígenes training, nominal 90%, destinos≤2023-12.
- Evidencia esperada: Residuos origen/horizonte y bandas del 90% congeladas.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-012 — Entrenar definitivo y registrar procedencia

- Prioridad: P1.
- Requisitos asociados: SFM-REP-001, SFM-REP-002.
- Dependencias: TASK-011.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/pipeline.py; scripts/train_sales_forecast.py; scripts/README.md y README.es.md; data/process/sales_forecast/<run>/.
- Criterios de aceptación: Fit de 96 meses menos warm-up, semilla 42, manifest y forecast de 24 pasos sin holdout.
- Pruebas/verificación: TST-007; TST-020.
- Estado actual: DONE — fit84,manifest,versiones/hashes y reproducibilidad.
- Evidencia esperada: Manifiesto, configuración y modelo local opcional.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-013 — Implementar métricas de error y baseline

- Prioridad: P1.
- Requisitos asociados: SFM-BAS-002, SFM-EVA-001, SFM-EVA-006, SFM-EVA-007, SFM-EVA-009.
- Dependencias: TASK-008, TASK-012.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/evaluation.py; tests/pipelines/sales_forecast/test_metrics.py.
- Criterios de aceptación: MSE USD², MAE/RMSE USD, WAPE%, MAPE/R²/bias y denominadores explícitos.
- Pruebas/verificación: TST-009; TST-021.
- Estado actual: DONE_TECHNICAL — métricas verificadas; aceptación académica de MSE% DEC002 permanece documentada como externa.
- Evidencia esperada: Golden cases y tabla modelo/baseline.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-014 — Implementar PSI de ingresos reproducible

- Prioridad: P1.
- Requisitos asociados: SFM-EVA-002, SFM-EVA-003.
- Dependencias: TASK-003, TASK-012.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/evaluation.py; tests/pipelines/sales_forecast/test_psi.py.
- Criterios de aceptación: Bins training, epsilon y overflow documentados; regional N/A.
- Pruebas/verificación: TST-010.
- Estado actual: DONE_TECHNICAL — PSI verificado, regionalN/A justificado; aceptación académica DEC005 permanece externa.
- Evidencia esperada: Histogramas proporciones y PSI nombrados.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-015 — Implementar Gini normalizado

- Prioridad: P1.
- Requisitos asociados: SFM-EVA-004.
- Dependencias: TASK-012.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/evaluation.py; tests/pipelines/sales_forecast/test_gini.py.
- Criterios de aceptación: Fórmula exacta, empates/negativos/degenerados controlados.
- Pruebas/verificación: TST-011.
- Estado actual: DONE — Gini de ordenación y golden cases.
- Evidencia esperada: Fixtures perfect/reverse/tie.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-016 — Implementar K2=R² según DEC-001

- Prioridad: P1.
- Requisitos asociados: SFM-EVA-005.
- Dependencias: TASK-001, TASK-013 y DEC-001.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/evaluation.py; tests/pipelines/sales_forecast/test_metrics.py; research.md.
- Criterios de aceptación: Supuesto explícito del propietario K2=R², fórmula y casos independientes verificados; metadata de decisión visible.
- Pruebas/verificación: TST-012.
- Estado actual: DONE — DEC-001 resuelta por supuesto del propietario; TST-012 verificado.
- Evidencia esperada: Decisión del propietario, resultados R²/alias y casos TST-012.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-017 — Evaluar holdout una vez con configuración congelada

- Prioridad: P1.
- Requisitos asociados: SFM-UNC-003, SFM-UNC-005, SFM-UNC-006.
- Dependencias: TASK-012, TASK-013, TASK-014, TASK-015.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/pipeline.py; data/eval/sales_forecast/<run>/.
- Criterios de aceptación: Evaluación de 24 meses, cobertura/anchura/fallos por horizonte; sin recalibración.
- Pruebas/verificación: TST-014; TST-022.
- Estado actual: DONE —24predicciones congeladas antes de scoring; K2=R² explícito por supuesto del propietario.
- Evidencia esperada: Predictions.csv y metrics.json; K2=R² y procedencia del supuesto visibles.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-018 — Generar gráficos estáticos para Finanzas

- Prioridad: P1.
- Requisitos asociados: SFM-VIS-001, SFM-VIS-002.
- Dependencias: TASK-017.
- Ficheros afectados propuestos: data/pipelines/sales_forecast/visualization.py; data/eval/sales_forecast/<run>/figures/.
- Criterios de aceptación: Real/predicho/límites/baseline, sombra90%, USD y periodo; diagnósticos.
- Pruebas/verificación: TST-023.
- Estado actual: DONE — figuras PNG/SVG y revisión visual.
- Evidencia esperada: PNG/SVG revisados visualmente.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-019 — Completar notebook reproducible de18 secciones

- Prioridad: P1.
- Requisitos asociados: SFM-DOC-001.
- Dependencias: TASK-018.
- Ficheros afectados propuestos: notebooks/sales_forecast.ipynb.
- Criterios de aceptación: Importa módulos, kernel reiniciado, ejecución ordenada sin duplicación.
- Pruebas/verificación: TST-024.
- Estado actual: DONE — notebook18 secciones,15 celdas ejecutadas sin errores.
- Evidencia esperada: Notebook ejecutado aislado y registro.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-020 — Completar tests obligatorios y casos manuales

- Prioridad: P1.
- Requisitos asociados: SFM-TST-001, SFM-TST-002.
- Dependencias: TASK-007, TASK-011, TASK-013, TASK-014, TASK-015.
- Ficheros afectados propuestos: tests/pipelines/sales_forecast/*.py.
- Criterios de aceptación: TST-001–016, incluida interpretación K2=R²; expected independiente.
- Pruebas/verificación: TST-001 a TST-016; TST-021.
- Estado actual: DONE —62pruebas pasan, TST-012 incluido.
- Evidencia esperada: JUnit/summary sin omisiones ocultas.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-021 — Verificar regresión y alcance seguro

- Prioridad: P1.
- Requisitos asociados: SFM-TST-003, SFM-DEL-002.
- Dependencias: TASK-019, TASK-020.
- Ficheros afectados propuestos: tests/pipelines/; data/eval/sales_forecast/<run>/validation.*.
- Criterios de aceptación: ML sin red/DB; comparar hashes de apps/contratos/raw y suite pertinente aislada.
- Pruebas/verificación: TST-025; DOC-004.
- Estado actual: DONE —159 de regresión, sin DB/env privados; scope original intacto.
- Evidencia esperada: Git diff y registro de comandos/limitaciones.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-022 — Redactar informe técnico y financiero

- Prioridad: P1.
- Requisitos asociados: SFM-EVA-008, SFM-UNC-007, SFM-DOC-002.
- Dependencias: TASK-017, TASK-018, TASK-019, TASK-021.
- Ficheros afectados propuestos: docs/model-training/SALES_FORECAST_REPORT.md.
- Criterios de aceptación: 16 apartados, no viabilidad automática, decisiones Finanzas y límites transparentes.
- Pruebas/verificación: DOC-002.
- Estado actual: DONE — informe completo, K2=R² y viabilidad UNDETERMINED explícitos.
- Evidencia esperada: Informe con métricas, figuras, manifest y testing.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## TASK-023 — Revisar DoD y preparar entrega Git autorizada

- Prioridad: P0.
- Requisitos asociados: SFM-DEL-004, SFM-DEL-006.
- Dependencias: TASK-016, TASK-022.
- Ficheros afectados propuestos: docs/specs/sales-forecast-model/validation-checklist.md; borrador PR local.
- Criterios de aceptación: Todos obligatorios verificados; validate-delivery; commit/push/PR sólo tras aprobación expresa.
- Pruebas/verificación: DOC-001 a DOC-004.
- Estado actual: DONE_LOCAL — revisión completa PASS, tres commits de código/tests/resultados creados y este commit documental cierra el SDD; push/PR no autorizados.
- Evidencia esperada: Diff revisado, descripción PR y revisión final válida.

## Conteos

23 tareas: P0: 9, P1: 14, P2: 0. Los estados DONE requieren la evidencia observada; TST-012 se verifica bajo el supuesto K2=R² del propietario;62pruebas pasan.

- Evidencia observada: [informe](../../model-training/SALES_FORECAST_REPORT.md), [validación](../../../data/eval/sales_forecast/20261230T164152722341Z-79d09510/validation.json) y [matriz actual](validation-checklist.md).

## Evidencia actual de DEC-001

[Corrida con K2=R²](../../../data/eval/sales_forecast/20261230T162430355534Z-38f0d23b/metrics.json). TASK-016 y TASK-020 verificadas con62 pruebas; evidencias anteriores conservadas como historia. No se crea commit/push/PR por resolver una métrica.

## Cierre de TASK-023

El propietario autorizó commits con «cierra y haz los commits». Revisión completa PASS en validation-checklist.md;62 pruebas ML/159 de regresión/notebook verificados. Las decisiones académicas/financieras y publicación permanecen fuera del cierre técnico local y documentadas. Los commits se separan por responsabilidad y se registran al finalizar; no se anuncia push/PR.

## Registro de entrega local

Implementación `6d72b34f323a5cf8afc125805212e1f4e17efdea`, pruebas/notebook `62a469432cb9549ec11f5e2531dc85ba0e606673` y resultados/informe `2e8e4fed889b383afb97018617b0b0049509ec5f`. Este commit documental completa el cierre de TASK-023. Toda comprobación técnica obligatoria tiene evidencia; las decisiones académicas/financieras y publicación permanecen separadas. No se han promovido datos o sistemas de producción.
