# Sales Forecast Model — especificación EARS

Fecha: 2026-12-30 (Europe/Madrid). Estado: **Cierre técnico local PASS; commits autorizados. K2=R² por supuesto explícito. Aceptación externa y publicación pendientes**.
Rama: `feature/sales-forecast-model`. Baseline: `48e2fa85c18fa4593170f6ae4602729cae368ce1` (`main`, actualizado mediante `git pull --ff-only origin main`).

## Contexto, objetivos y stakeholders

HealthCore opera 12 clínicas (9 US/3 UK). Finanzas solicita una prueba de viabilidad para anticipar ventas, medir error, estacionalidad, generalización e incertidumbre antes de financiar un dashboard. Tom Callahan (Revenue Cycle/Finanzas) interpreta el error; Sandra Okonkwo decide la siguiente fase; Marcus Reid aporta contexto de demanda; James Osei revisa arquitectura y reproducibilidad. El responsable académico aclara K2. Claire Whitfield lideraría revisión si el alcance afectase PHI, privacidad, auditoría, retención o transferencias internacionales.

El CSV original del ejercicio es agregado y **sintético según B§4**; su existencia no demuestra viabilidad ni capacidades aprobadas de forecasting. El sistema observado es un prototipo pre-MVP, sin autorización clínica/piloto/producción.

## Fuentes y precedencia

- O: solicitud adjunta «HealthCore — Sales Forecast Model», §§1–29, recibida en esta sesión; sus secciones se trazan íntegramente en [checklist](validation-checklist.md).
- A: [AGENTS.md](../../../AGENTS.md); C: [CONTEXT.md](../../../CONTEXT.md).
- B: [briefing de ventas](../../model-training/healthcore-BRIEFING.es.md).
- R: [auditoría y discrepancias](research.md); E: código/configuración del baseline y [contrato real](data-contract.md).
- Contexto leído en orden C,A,MemoryBank product-context/technology-stack/current-state; después README del MemoryBank, conventions, índices Rules/skills, Rules01/07/09 y04/05 por datos/negocio. Rules02/03/08 consultadas para el diseño futuro; sus globs no activan cambios de apps en esta fase. README raíz, docs, raw, pipelines, process, eval, scripts y business_performance contrastados.

Precedencia: C negocio; código/configuración estado técnico; MemoryBank contexto persistente; README convenciones; Rules instrucciones aplicables. Discrepancias registradas en R01–R07, sin editar fuentes. No se modifican MemoryBank ni Rules para documentar propuestas porque A los excluye expresamente.

## Alcance y exclusiones

Ahora: inspección, rama/baseline, auditoría, contrato y siete documentos en `docs/specs/sales-forecast-model/`, siguiendo la convención existente. Futuro, sólo tras aprobación: carga, EDA, preparación causal, split 96/24, baseline estacional, RF, validación interna, métricas, intervalos, gráficos estáticos, notebook, tests e informe.

Excluidos: dashboard interactivo, frontend/backoffice, FastAPI/endpoints, telemetría/KPI, DB/migraciones, producción, reentrenamiento automático, MLOps externo, nuevos servicios, datos de pacientes y reemplazo sintético del CSV provisto. En esta fase tampoco código funcional, instalación, entrenamiento, commit/push/PR/merge/despliegue. La estructura propuesta no concede permiso sobre archivos protegidos.

## Requisitos

Cada bloque contiene una declaración EARS atómica. P0 protege integridad/independencia/alcance; P1 completa la implementación; no hay P2 obligatorio. `DOC-*` son verificaciones documentales; `TST-*` son pruebas futuras definidas en la matriz. Una dependencia DEC abierta no equivale a requisito cumplido.

### SFM-GIT-001 — Rama verificada

- Tipo EARS: Event-driven.
- Declaración: **WHEN se inicie una escritura del SDD, THE SYSTEM SHALL verificar que la rama activa sea feature/sales-forecast-model.**
- Fuente: O§2; A. Prioridad: P0.
- Justificación: Aísla el expediente respecto a main y cumple la condición bloqueante de escritura.
- Criterios de aceptación: Nombre exacto antes de crear documentos; baseline registrado.
- Método de verificación: DOC-001; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-001 en tasks.md.
- Referencias: diseño D0 en plan.md; TASK-001; DOC-001.

### SFM-GIT-002 — Preservación del trabajo previo

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF existen cambios locales previos, THEN THE SYSTEM SHALL detener la preparación de rama hasta obtener instrucciones expresas del propietario.**
- Fuente: O§2; A. Prioridad: P0.
- Justificación: Evita perder las fuentes aportadas o cambios del propietario.
- Criterios de aceptación: No stash/reset/traslado; autorización de esta sesión y tres hashes intactos.
- Método de verificación: DOC-001; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-001 en tasks.md.
- Referencias: diseño D0 en plan.md; TASK-001; DOC-001.

### SFM-GIT-003 — Baseline desde main

- Tipo EARS: Event-driven.
- Declaración: **WHEN se prepare la rama autorizada, THE SYSTEM SHALL registrar el SHA de main actualizado mediante fast-forward.**
- Fuente: O§2. Prioridad: P0.
- Justificación: Permite distinguir el nuevo alcance de los incrementos de la rama previa.
- Criterios de aceptación: main no divergente, pull ff-only y SHA completo verificables.
- Método de verificación: DOC-001; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-001 en tasks.md.
- Referencias: diseño D0 en plan.md; TASK-001; DOC-001.

### SFM-DAT-001 — Origen principal

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL cargar exclusivamente data/raw/healthcore_sales.csv como histórico del ejercicio.**
- Fuente: O§7; B§2. Prioridad: P0.
- Justificación: Evita evaluar un archivo alternativo o generado en lugar del original provisto.
- Criterios de aceptación: Ruta registrada; ninguna sustitución por copia ni generación sintética para evaluar.
- Método de verificación: TST-015; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-003 en tasks.md.
- Referencias: diseño D1 en plan.md; TASK-003; TST-015.

### SFM-DAT-002 — Contrato real

- Tipo EARS: Event-driven.
- Declaración: **WHEN se cargue el CSV, THE SYSTEM SHALL validar el esquema descrito en data-contract.md.**
- Fuente: O§7–8; B§2. Prioridad: P0.
- Justificación: Evita entrenar sobre columnas, tipos o periodos incompatibles con el objetivo.
- Criterios de aceptación: Cinco columnas, tipos, clave month/region, finitud y periodicidad verificados.
- Método de verificación: TST-017; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-003 en tasks.md.
- Referencias: diseño D1 en plan.md; TASK-003; TST-017.

### SFM-DAT-003 — Integridad inmutable

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL conservar inalterados los bytes del CSV original.**
- Fuente: O§7; A; R04. Prioridad: P0.
- Justificación: Hace verificable que ningún procesamiento ha reemplazado el histórico.
- Criterios de aceptación: SHA-256 antes/después igual al contrato; transformaciones fuera de raw.
- Método de verificación: TST-015; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-003 en tasks.md.
- Referencias: diseño D1 en plan.md; TASK-003; TST-015.

### SFM-DAT-004 — Serie consolidada

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL utilizar revenue_usd de region consolidated como objetivo.**
- Fuente: B§2; O§7. Prioridad: P0.
- Justificación: Mantiene el objetivo empresarial agregado mensual definido por Finanzas.
- Criterios de aceptación: 120 objetivos mensuales; region constante no entra como predictor.
- Método de verificación: TST-017; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-003 en tasks.md.
- Referencias: diseño D1 en plan.md; TASK-003; TST-017.

### SFM-DAT-005 — Fechas inválidas

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF una fecha no es parseable o no es el primer día del mes, THEN THE SYSTEM SHALL rechazar el dataset.**
- Fuente: O§8. Prioridad: P0.
- Justificación: Una fecha inválida impide determinar causalidad y horizonte correctamente.
- Criterios de aceptación: Caso sintético inválido produce error de contrato sin entrenamiento.
- Método de verificación: TST-017; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-003 en tasks.md.
- Referencias: diseño D1 en plan.md; TASK-003; TST-017.

### SFM-DAT-006 — Periodos completos

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF faltan meses o se repite una clave temporal consolidada, THEN THE SYSTEM SHALL detener el experimento sin inventar registros.**
- Fuente: O§8,10; B§5. Prioridad: P0.
- Justificación: Los huecos y duplicados alteran el significado de lags y el split obligatorio.
- Criterios de aceptación: Calendario mensual 2016–2025 exacto; duplicado/gap bloquea.
- Método de verificación: TST-017; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-003 en tasks.md.
- Referencias: diseño D1 en plan.md; TASK-003; TST-017.

### SFM-DAT-007 — Orden cronológico

- Tipo EARS: Event-driven.
- Declaración: **WHEN el contrato sea válido, THE SYSTEM SHALL ordenar la serie por month antes del split.**
- Fuente: O§8. Prioridad: P1.
- Justificación: Garantiza que las operaciones temporales siguen el calendario aun si cambia el orden físico.
- Criterios de aceptación: Permutación de entrada produce misma secuencia y resultados.
- Método de verificación: TST-017; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-003 en tasks.md.
- Referencias: diseño D1 en plan.md; TASK-003; TST-017.

### SFM-DAT-008 — EDA de entrenamiento

- Tipo EARS: State-driven.
- Declaración: **WHILE se tomen decisiones de modelado, THE SYSTEM SHALL limitar el análisis exploratorio a los primeros ocho años.**
- Fuente: O§9. Prioridad: P0.
- Justificación: Evita adaptar el diseño al periodo reservado para evaluación independiente.
- Criterios de aceptación: Histórico completo sólo en informe de integridad; distribución, tendencia, extremos, correlaciones y estacionalidad decisorias sólo 2016–2023.
- Método de verificación: TST-018; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-004 en tasks.md.
- Referencias: diseño D1 en plan.md; TASK-004; TST-018.

### SFM-PRE-001 — Nulos por tipo

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL aplicar la política diferenciada de nulos del contrato de datos.**
- Fuente: O§8.2. Prioridad: P1.
- Justificación: Evita que la preparación distorsione observaciones válidas o aprenda datos del periodo futuro.
- Criterios de aceptación: Fechas/target ausentes bloquean; numérico predictor usa mediana training sólo si se habilita; categórico usa sentinel sin aprendizaje.
- Método de verificación: TST-008; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-005 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-005; TST-008.

### SFM-PRE-002 — Ajuste de transformaciones

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF una transformación aprende parámetros, THEN THE SYSTEM SHALL ajustarla exclusivamente con la porción de entrenamiento correspondiente.**
- Fuente: O§8,11. Prioridad: P0.
- Justificación: Evita aprender distribuciones de datos futuros durante la preparación.
- Criterios de aceptación: Spy de fit y perturbación del futuro no cambian parámetros training/fold.
- Método de verificación: TST-004; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-005 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-005; TST-004.

### SFM-PRE-003 — Escalado justificado

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL documentar la decisión de escalado según el algoritmo elegido.**
- Fuente: O§8.3. Prioridad: P1.
- Justificación: Evita que la preparación distorsione observaciones válidas o aprenda datos del periodo futuro.
- Criterios de aceptación: Random Forest sin escalado; cualquier excepción exige justificación y fit causal.
- Método de verificación: TST-004; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-005 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-005; TST-004.

### SFM-PRE-004 — Extremos no eliminados por conveniencia

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF se detecta un valor extremo válido, THEN THE SYSTEM SHALL conservarlo salvo decisión de calidad documentada independiente del holdout.**
- Fuente: O§8–9. Prioridad: P1.
- Justificación: Evita que la preparación distorsione observaciones válidas o aprenda datos del periodo futuro.
- Criterios de aceptación: Regla training registrada; ninguna poda de errores test.
- Método de verificación: TST-018; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-004 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-004; TST-018.

### SFM-FEA-001 — Calendario futuro conocido

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL derivar las variables de calendario únicamente de fechas conocidas en el instante de corte.**
- Fuente: O§9,11; B§6. Prioridad: P0.
- Justificación: Hace que las entradas representen información disponible en el instante de predicción.
- Criterios de aceptación: Mes seno/coseno, índice temporal y trimestre son independientes de targets futuros.
- Método de verificación: TST-005; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-006 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-006; TST-005.

### SFM-FEA-002 — Lags causales

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL desplazar las ventas históricas antes de construir lags y estadísticas rodantes.**
- Fuente: O§11; B§6. Prioridad: P0.
- Justificación: Hace que las entradas representen información disponible en el instante de predicción.
- Criterios de aceptación: Lags 1/12 y rolling 3/12 usan como máximo t-1; no ventanas centradas.
- Método de verificación: TST-005; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-006 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-006; TST-005.

### SFM-FEA-003 — Warm-up explícito

- Tipo EARS: Event-driven.
- Declaración: **WHEN se creen features con historia insuficiente, THE SYSTEM SHALL excluir sólo las filas de warm-up de entrenamiento documentadas.**
- Fuente: O§8,11. Prioridad: P1.
- Justificación: Hace que las entradas representen información disponible en el instante de predicción.
- Criterios de aceptación: Máximo 12 primeros meses; test conserva 24 filas; denominador métrico intacto.
- Método de verificación: TST-008; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-006 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-006; TST-008.

### SFM-SPL-001 — Ocho años de desarrollo

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL reservar 2016-01-01 a 2023-12-01 para entrenamiento y selección.**
- Fuente: O§10; B§4,6. Prioridad: P0.
- Justificación: Mantiene la independencia temporal y el horizonte obligatorio de evaluación.
- Criterios de aceptación: 96 meses antes de warm-up; split por fecha con corte exclusivo 2024-01-01.
- Método de verificación: TST-001; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-005 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-005; TST-001.

### SFM-SPL-002 — Dos años independientes

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL reservar 2024-01-01 a 2025-12-01 para evaluación final independiente.**
- Fuente: O§10; B§4,6. Prioridad: P0.
- Justificación: Mantiene la independencia temporal y el horizonte obligatorio de evaluación.
- Criterios de aceptación: 24 meses, sin solapamiento y train.max < test.min.
- Método de verificación: TST-002; TST-003; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-005 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-005; TST-002; TST-003.

### SFM-SPL-003 — Sin split aleatorio

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL utilizar límites de calendario inmutables para dividir la serie.**
- Fuente: O§10. Prioridad: P0.
- Justificación: Mantiene la independencia temporal y el horizonte obligatorio de evaluación.
- Criterios de aceptación: Ningún shuffle/train_test_split aleatorio o ajuste de límites por métricas.
- Método de verificación: TST-001; TST-002; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-005 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-005; TST-001; TST-002.

### SFM-LEA-001 — Target excluido

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL excluir revenue_usd contemporáneo de la matriz de predictores.**
- Fuente: O§11. Prioridad: P0.
- Justificación: Evita evaluar un forecast que dispone de información futura inaccesible en la operación propuesta.
- Criterios de aceptación: Lista positiva de features; no target ni alias de objetivo.
- Método de verificación: TST-006; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-007 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-007; TST-006.

### SFM-LEA-002 — Variables desconocidas

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF una variable no está disponible en el instante de corte, THEN THE SYSTEM SHALL excluirla de las entradas futuras reales.**
- Fuente: O§11; B§2. Prioridad: P0.
- Justificación: Evita evaluar un forecast que dispone de información futura inaccesible en la operación propuesta.
- Criterios de aceptación: visits_count y avg_revenue_per_visit_usd contemporáneos excluidos; ninguna estimación usando holdout.
- Método de verificación: TST-006; TST-016; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-007 en tasks.md.
- Referencias: diseño D2 en plan.md; TASK-007; TST-006; TST-016.

### SFM-LEA-003 — Forecast fijo 24 pasos

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL generar las 24 predicciones principales desde 2023-12-01 sin incorporar ventas reales posteriores al corte.**
- Fuente: O§11. Prioridad: P0.
- Justificación: Mide el caso empresarial de anticipar dos años desde un único corte.
- Criterios de aceptación: Buffer recursivo añade predicciones; cambiar y_test no cambia y_hat ni intervalos.
- Método de verificación: TST-016; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-009 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-009; TST-016.

### SFM-LEA-004 — Selección independiente

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL excluir el holdout de la selección de features, algoritmo, hiperparámetros y transformaciones.**
- Fuente: O§9–14. Prioridad: P0.
- Justificación: Evita evaluar un forecast que dispone de información futura inaccesible en la operación propuesta.
- Criterios de aceptación: APIs de tuning sólo reciben training; manifest de fold sin fechas 2024–2025.
- Método de verificación: TST-018; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-010 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-010; TST-018.

### SFM-LEA-005 — Walk-forward diferenciado

- Tipo EARS: Optional Feature.
- Declaración: **WHERE se habilite walk-forward con actualización real, THE SYSTEM SHALL reportarlo como escenario distinto del forecast fijo de 24 meses.**
- Fuente: O§11. Prioridad: P1.
- Justificación: Evita evaluar un forecast que dispone de información futura inaccesible en la operación propuesta.
- Criterios de aceptación: Tabla/título separados; no sustituye resultado principal ni usa observaciones futuras en él.
- Método de verificación: TST-016; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-009 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-009; TST-016.

### SFM-BAS-001 — Referencia estacional

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL producir un baseline seasonal naive con periodo de doce meses desde el mismo corte fijo.**
- Fuente: O§12; B§4. Prioridad: P1.
- Justificación: Permite comprobar si el modelo aporta mejora frente a una estrategia simple reproducible.
- Criterios de aceptación: 2024 repite 2023 y 2025 repite predicciones 2024; misma lógica en folds.
- Método de verificación: TST-019; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-008 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-008; TST-019.

### SFM-BAS-002 — Comparación equivalente

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL comparar baseline y modelo sobre las mismas 24 fechas y restricciones de disponibilidad.**
- Fuente: O§12. Prioridad: P1.
- Justificación: Permite comprobar si el modelo aporta mejora frente a una estrategia simple reproducible.
- Criterios de aceptación: Mismo vector observado, horizonte y métricas; no elegir baseline con test.
- Método de verificación: TST-019; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-013 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-013; TST-019.

### SFM-MOD-001 — Algoritmo permitido

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL entrenar Random Forest Regressor o XGBoost Regressor como estimador principal.**
- Fuente: O§13; B§6. Prioridad: P1.
- Justificación: Permite seleccionar un estimador mantenible sin presuponer precisión no demostrada.
- Criterios de aceptación: ADR documentado; propuesta RF sin afirmar precisión antes de experimentos.
- Método de verificación: TST-007; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-010 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-010; TST-007.

### SFM-MOD-002 — Comparación argumentada

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL documentar la elección de algoritmo con los diez criterios de research.md.**
- Fuente: O§13. Prioridad: P1.
- Justificación: Permite seleccionar un estimador mantenible sin presuponer precisión no demostrada.
- Criterios de aceptación: Volumen, interpretabilidad, precisión, overfit, ajuste, coste, mantenimiento, estacionalidad, extrapolación y Finanzas cubiertos.
- Método de verificación: DOC-002; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-010 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-010; DOC-002.

### SFM-MOD-003 — Límite de extrapolación

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL evaluar y reportar la limitación de extrapolación de tendencias de los árboles.**
- Fuente: O§13. Prioridad: P1.
- Justificación: Permite seleccionar un estimador mantenible sin presuponer precisión no demostrada.
- Criterios de aceptación: Curvas training-only y comparación por horizonte; opción de tendencia sólo seleccionada internamente.
- Método de verificación: TST-018; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-010 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-010; TST-018.

### SFM-VAL-001 — Validación cronológica interna

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL utilizar backtests de origen móvil íntegramente contenidos en 2016–2023.**
- Fuente: O§14. Prioridad: P0.
- Justificación: Evalúa generalización temporal sin consumir el holdout final.
- Criterios de aceptación: Orígenes y destinos auditables; entrenamiento de cada fold anterior al destino.
- Método de verificación: TST-003; TST-018; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-010 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-010; TST-003; TST-018.

### SFM-VAL-002 — Horizonte representativo

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL validar cada candidato con trayectorias recursivas de 24 meses desde cada origen interno.**
- Fuente: O§11,14. Prioridad: P0.
- Justificación: Evalúa generalización temporal sin consumir el holdout final.
- Criterios de aceptación: No teacher forcing; selección basada en MAE de trayectorias completas, desempate RMSE.
- Método de verificación: TST-016; TST-018; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-010 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-010; TST-016; TST-018.

### SFM-VAL-003 — Congelación previa

- Tipo EARS: Event-driven.
- Declaración: **WHEN se termine la selección interna, THE SYSTEM SHALL congelar configuración y método de incertidumbre antes de abrir el holdout.**
- Fuente: O§14–16. Prioridad: P0.
- Justificación: Evalúa generalización temporal sin consumir el holdout final.
- Criterios de aceptación: Registro con parámetros, fechas, política de features y cobertura antes de evaluación.
- Método de verificación: TST-018; TST-014; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-011 en tasks.md.
- Referencias: diseño D3 en plan.md; TASK-011; TST-018; TST-014.

### SFM-REP-001 — Semilla fija

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL fijar random_state=42 para los componentes estocásticos.**
- Fuente: O§14. Prioridad: P1.
- Justificación: Permite reconstruir el experimento y auditar la procedencia de sus resultados.
- Criterios de aceptación: Dos corridas con mismo entorno/entrada dan mismas predicciones dentro de tolerancia registrada.
- Método de verificación: TST-007; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-012 en tasks.md.
- Referencias: diseño D4 en plan.md; TASK-012; TST-007.

### SFM-REP-002 — Manifiesto reproducible

- Tipo EARS: Event-driven.
- Declaración: **WHEN se ejecute un experimento, THE SYSTEM SHALL registrar su configuración y procedencia.**
- Fuente: O§14,20. Prioridad: P1.
- Justificación: Permite reconstruir el experimento y auditar la procedencia de sus resultados.
- Criterios de aceptación: Python, versiones, semilla, parámetros, SHA dataset, commit, límites, folds, calibración y métricas en manifest.
- Método de verificación: TST-020; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-012 en tasks.md.
- Referencias: diseño D4 en plan.md; TASK-012; TST-020.

### SFM-REP-003 — Gestor uv

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL gestionar las dependencias Python exclusivamente mediante uv en el proyecto existente.**
- Fuente: O§20; A. Prioridad: P0.
- Justificación: Permite reconstruir el experimento y auditar la procedencia de sus resultados.
- Criterios de aceptación: Sin pip/pipenv/uv init; modificación de deps sólo con aprobación explícita futura.
- Método de verificación: DOC-002; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-002 en tasks.md.
- Referencias: diseño D0 en plan.md; TASK-002; DOC-002.

### SFM-EVA-001 — MSE exacto

- Tipo EARS: Event-driven.
- Declaración: **WHEN existan predicciones finales, THE SYSTEM SHALL calcular MSE sobre las 24 observaciones del holdout.**
- Fuente: O§15.1; B§3. Prioridad: P1.
- Justificación: Hace que el resultado tenga una interpretación matemática verificable y útil para Finanzas.
- Criterios de aceptación: Σ(y-yhat)^2/n en USD²; caso y=[1,3],p=[2,1] da 2.5.
- Método de verificación: TST-009; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-013 en tasks.md.
- Referencias: diseño D5 en plan.md; TASK-013; TST-009.

### SFM-EVA-002 — PSI reproducible

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL calcular PSI con bins definidos exclusivamente con training y política explícita de ceros.**
- Fuente: O§15.2. Prioridad: P1.
- Justificación: Hace que el resultado tenga una interpretación matemática verificable y útil para Finanzas.
- Criterios de aceptación: Dos PSI nombrados en research; sin optimizar bins con test; ejemplo independiente.
- Método de verificación: TST-010; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-014 en tasks.md.
- Referencias: diseño D5 en plan.md; TASK-014; TST-010.

### SFM-EVA-003 — PSI regional no inventado

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF no existen visitas desagregadas US/UK, THEN THE SYSTEM SHALL marcar el PSI de mezcla regional como no calculable.**
- Fuente: B§3,5; O§7,15. Prioridad: P0.
- Justificación: Hace que el resultado tenga una interpretación matemática verificable y útil para Finanzas.
- Criterios de aceptación: Sin descomponer 75/25; no etiquetar PSI de ingresos como drift regional.
- Método de verificación: TST-010; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-014 en tasks.md.
- Referencias: diseño D5 en plan.md; TASK-014; TST-010.

### SFM-EVA-004 — Gini de regresión explícito

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL calcular el Gini normalizado de ordenación según research.md.**
- Fuente: O§15.3; B§3. Prioridad: P1.
- Justificación: Hace que el resultado tenga una interpretación matemática verificable y útil para Finanzas.
- Criterios de aceptación: Orden estable, perfect ordering, empates y degenerados probados; no 2*AUC-1.
- Método de verificación: TST-011; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-015 en tasks.md.
- Referencias: diseño D5 en plan.md; TASK-015; TST-011.

### SFM-EVA-005 — K2 como R² por decisión explícita

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL reportar K2 como el coeficiente de determinación R² bajo el supuesto explícito DEC-001 acordado con el propietario para este ejercicio.**
- Fuente: O§15.4; B§6; instrucción posterior del propietario «supongamos que es R2». Prioridad: P0.
- Justificación: Resuelve la ambigüedad por decisión trazable del propietario, sin atribuir una definición universal o confirmación académica al término K2.
- Criterios de aceptación: K2=R²=1−SSE/SST; metadata conserva nombre canónico r_squared y origen del supuesto; devuelve None con varianza real cero; rechaza entradas inválidas. Casos perfectos1, media0, negativos−1.5/−3 e indefinidos comprobados independientemente.
- Método de verificación: TST-012; DOC-002; métricas de modelo y baseline con alias explícito.
- Dependencias: DEC-001 resuelta por supuesto del propietario; prerrequisitos de TASK-016 en tasks.md.
- Referencias: diseño D5 en plan.md; TASK-016; TST-012; DOC-002.

### SFM-EVA-006 — Métricas financieras

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL reportar MAE, RMSE, WAPE, MAPE aplicable, R² y bias junto al MSE.**
- Fuente: O§15.5. Prioridad: P1.
- Justificación: Hace que el resultado tenga una interpretación matemática verificable y útil para Finanzas.
- Criterios de aceptación: USD para MAE/RMSE/bias y porcentaje para WAPE; casos degenerados explícitos.
- Método de verificación: TST-021; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-013 en tasks.md.
- Referencias: diseño D5 en plan.md; TASK-013; TST-021.

### SFM-EVA-007 — Mejora frente a referencia

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL reportar la mejora relativa frente al baseline con la métrica nombrada.**
- Fuente: O§12,15.5. Prioridad: P1.
- Justificación: Hace que el resultado tenga una interpretación matemática verificable y útil para Finanzas.
- Criterios de aceptación: 100*(MAE_baseline-MAE_modelo)/MAE_baseline; cero denominador => N/A.
- Método de verificación: TST-021; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-013 en tasks.md.
- Referencias: diseño D5 en plan.md; TASK-013; TST-021.

### SFM-EVA-008 — Umbral de negocio pendiente

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF Finanzas no establece un umbral aceptable de error, THEN THE SYSTEM SHALL identificar esa decisión como pendiente.**
- Fuente: O§15.5. Prioridad: P1.
- Justificación: Hace que el resultado tenga una interpretación matemática verificable y útil para Finanzas.
- Criterios de aceptación: Sin umbral inventado; ninguna viabilidad automática por MSE/R².
- Método de verificación: DOC-002; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: DEC-004; prerrequisitos de TASK-022 en tasks.md.
- Referencias: diseño D7 en plan.md; TASK-022; DOC-002.

### SFM-EVA-009 — MSE porcentual dimensional

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL diferenciar el MSE en USD² de las normalizaciones porcentuales de error propuestas a Finanzas.**
- Fuente: B§3; O§15.1,15.5; R02. Prioridad: P1.
- Justificación: Hace que el resultado tenga una interpretación matemática verificable y útil para Finanzas.
- Criterios de aceptación: RMSE/media y MSE/media² etiquetados distintos; no MSE/media como porcentaje.
- Método de verificación: TST-021; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: DEC-002; prerrequisitos de TASK-013 en tasks.md.
- Referencias: diseño D5 en plan.md; TASK-013; TST-021.

### SFM-UNC-001 — Método documentado

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL estimar intervalos de predicción con un método reproducible compatible con el modelo elegido.**
- Fuente: O§16. Prioridad: P1.
- Justificación: Permite medir incertidumbre temporal con supuestos y soporte residual explícitos.
- Criterios de aceptación: Residuos históricos por horizonte, nominal 90%, supuestos/soporte y alternativas descritos.
- Método de verificación: TST-013; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-011 en tasks.md.
- Referencias: diseño D6 en plan.md; TASK-011; TST-013.

### SFM-UNC-002 — Calibración sin holdout

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL calibrar las bandas usando exclusivamente predicciones históricas cuyo destino pertenezca a 2016–2023.**
- Fuente: O§16. Prioridad: P0.
- Justificación: Permite medir incertidumbre temporal con supuestos y soporte residual explícitos.
- Criterios de aceptación: Manifiesto origen/destino residual; ningún residuo 2024–2025.
- Método de verificación: TST-014; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-011 en tasks.md.
- Referencias: diseño D6 en plan.md; TASK-011; TST-014.

### SFM-UNC-003 — Sin residuos finales reutilizados

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF se evalúan intervalos en el holdout, THEN THE SYSTEM SHALL impedir recalibrarlos con errores de ese holdout.**
- Fuente: O§16. Prioridad: P0.
- Justificación: Permite medir incertidumbre temporal con supuestos y soporte residual explícitos.
- Criterios de aceptación: Modificar y_test sólo afecta métricas de cobertura, no bandas ni predicciones.
- Método de verificación: TST-014; TST-016; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-017 en tasks.md.
- Referencias: diseño D6 en plan.md; TASK-017; TST-014; TST-016.

### SFM-UNC-004 — Nivel nominal justificado

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL declarar un nivel nominal de cobertura de 90% antes de la evaluación final.**
- Fuente: O§16. Prioridad: P1.
- Justificación: Permite medir incertidumbre temporal con supuestos y soporte residual explícitos.
- Criterios de aceptación: Compromiso exploratorio anchura/cobertura, no garantía estadística ni SLA financiero.
- Método de verificación: TST-013; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-011 en tasks.md.
- Referencias: diseño D6 en plan.md; TASK-011; TST-013.

### SFM-UNC-005 — Anchura por horizonte

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL reportar la incertidumbre y su soporte residual para cada horizonte de 1 a 24 meses.**
- Fuente: O§16. Prioridad: P1.
- Justificación: Permite medir incertidumbre temporal con supuestos y soporte residual explícitos.
- Criterios de aceptación: q_h empírico y envelope no decreciente; tamaño muestral y dependencia advertidos.
- Método de verificación: TST-013; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-017 en tasks.md.
- Referencias: diseño D6 en plan.md; TASK-017; TST-013.

### SFM-UNC-006 — Evaluación de bandas

- Tipo EARS: Event-driven.
- Declaración: **WHEN se abra el holdout, THE SYSTEM SHALL calcular cobertura empírica, anchura media y tasas de fallo inferior y superior.**
- Fuente: O§16. Prioridad: P1.
- Justificación: Permite medir incertidumbre temporal con supuestos y soporte residual explícitos.
- Criterios de aceptación: 24 indicadores, grupos h1–6/7–12/13–18/19–24; límites coherentes.
- Método de verificación: TST-022; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-017 en tasks.md.
- Referencias: diseño D6 en plan.md; TASK-017; TST-022.

### SFM-UNC-007 — Interpretación honesta

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL describir las bandas como intervalos de predicción empíricos sin afirmar cobertura garantizada bajo dependencia temporal.**
- Fuente: O§16. Prioridad: P0.
- Justificación: Evita que Finanzas interprete soporte residual escaso como garantía de riesgo.
- Criterios de aceptación: No intervalo de confianza ni dispersión de árboles como garantía; refit final/shift señalados.
- Método de verificación: DOC-002; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-022 en tasks.md.
- Referencias: diseño D6 en plan.md; TASK-022; DOC-002.

### SFM-VIS-001 — Serie comparativa

- Tipo EARS: Event-driven.
- Declaración: **WHEN se evalúe el holdout, THE SYSTEM SHALL generar una figura temporal con reales, predicciones y ambos límites de intervalo.**
- Fuente: O§17; B§6. Prioridad: P1.
- Justificación: Permite a Finanzas comparar importes y riesgo durante el periodo evaluado.
- Criterios de aceptación: Área sombreada, leyenda, fechas, USD, nominal 90%, periodo2024–2025, título y baseline legible.
- Método de verificación: TST-023; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-018 en tasks.md.
- Referencias: diseño D7 en plan.md; TASK-018; TST-023.

### SFM-VIS-002 — Gráficos diagnósticos

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL generar diagnósticos estáticos que expliquen el error y la limitación temporal.**
- Fuente: O§17. Prioridad: P1.
- Justificación: Permite a Finanzas comparar importes y riesgo durante el periodo evaluado.
- Criterios de aceptación: Histórico con corte, residuos temporales/distribución, error por horizonte y comparación baseline; importancia opcional training-only.
- Método de verificación: TST-023; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-018 en tasks.md.
- Referencias: diseño D7 en plan.md; TASK-018; TST-023.

### SFM-DOC-001 — Notebook modular

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL documentar el experimento en un notebook que reutilice los módulos del pipeline.**
- Fuente: O§19. Prioridad: P1.
- Justificación: Permite reproducir y revisar el resultado sin duplicar implementaciones.
- Criterios de aceptación: 18 secciones de plan; ningún split/feature/métrica duplicado; ejecución limpia.
- Método de verificación: TST-024; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-019 en tasks.md.
- Referencias: diseño D7 en plan.md; TASK-019; TST-024.

### SFM-DOC-002 — Informe final

- Tipo EARS: Event-driven.
- Declaración: **WHEN se complete la implementación autorizada, THE SYSTEM SHALL generar docs/model-training/SALES_FORECAST_REPORT.md.**
- Fuente: O§25. Prioridad: P1.
- Justificación: Permite reproducir y revisar el resultado sin duplicar implementaciones.
- Criterios de aceptación: 16 apartados y resultados/estimaciones/supuestos/limitaciones/pendientes separados.
- Método de verificación: DOC-002; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-022 en tasks.md.
- Referencias: diseño D7 en plan.md; TASK-022; DOC-002.

### SFM-DOC-003 — SDD completo

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL mantener siete documentos SDD coherentes con trazabilidad del enunciado a evidencia.**
- Fuente: O§22–23,29. Prioridad: P0.
- Justificación: Permite reproducir y revisar el resultado sin duplicar implementaciones.
- Criterios de aceptación: spec,plan,tasks,research,data-contract,traceability-matrix,validation-checklist; IDs únicos/enlaces válidos.
- Método de verificación: DOC-002; DOC-003; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-001 en tasks.md.
- Referencias: diseño D0 en plan.md; TASK-001; DOC-002; DOC-003.

### SFM-TST-001 — Pruebas obligatorias

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL implementar los dieciséis tests obligatorios en tests/pipelines/sales_forecast/.**
- Fuente: O§21. Prioridad: P1.
- Justificación: Verifica los riesgos metodológicos y cálculos con evidencia independiente.
- Criterios de aceptación: TST-001–016 verificados; TST-012 interpreta K2=R² bajo DEC-001 y casos independientes; no confundir aceptación externa con validación local.
- Método de verificación: TST-001 a TST-016; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-020 en tasks.md.
- Referencias: diseño D8 en plan.md; TASK-020; TST-001 a TST-016.

### SFM-TST-002 — Casos de métricas independientes

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL validar las métricas con fixtures pequeños de resultados calculables independientemente.**
- Fuente: O§21. Prioridad: P1.
- Justificación: Verifica los riesgos metodológicos y cálculos con evidencia independiente.
- Criterios de aceptación: Expectativas numéricas en research; no reusar algoritmo bajo prueba para generar expected.
- Método de verificación: TST-009 a TST-012; TST-021; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-020 en tasks.md.
- Referencias: diseño D8 en plan.md; TASK-020; TST-009 a TST-012; TST-021.

### SFM-TST-003 — Regresión aislada

- Tipo EARS: Event-driven.
- Declaración: **WHEN se valide la implementación, THE SYSTEM SHALL ejecutar comprobaciones pertinentes sin alterar sistemas compartidos.**
- Fuente: O§21,26; A. Prioridad: P1.
- Justificación: Verifica los riesgos metodológicos y cálculos con evidencia independiente.
- Criterios de aceptación: Tests ML sin DB/red; regresión sólo en entorno sintético aislado aprobado.
- Método de verificación: TST-025; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-021 en tasks.md.
- Referencias: diseño D8 en plan.md; TASK-021; TST-025.

### SFM-DEL-001 — Arquitectura conservada

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL ubicar el pipeline en data/pipelines y sus resultados en process/eval.**
- Fuente: O§18; A; Rules04. Prioridad: P0.
- Justificación: Mantiene la entrega revisable dentro del alcance y las autorizaciones del propietario.
- Criterios de aceptación: Sin segunda app/servicio/API, módulos compactos; docs/specs convención actual.
- Método de verificación: DOC-002; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-002 en tasks.md.
- Referencias: diseño D0 en plan.md; TASK-002; DOC-002.

### SFM-DEL-002 — Sin PHI ni certificación

- Tipo EARS: Ubiquitous.
- Declaración: **THE SYSTEM SHALL limitar este ejercicio al dataset agregado sintético provisto sin introducir identificadores de pacientes.**
- Fuente: A; C; B§1,4. Prioridad: P0.
- Justificación: Mantiene el ejercicio agregado dentro del alcance autorizado sin atribuir aprobación normativa.
- Criterios de aceptación: Sin PHI/secretos/integraciones nuevas; no declarar cumplimiento, piloto o producción.
- Método de verificación: DOC-004; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-021 en tasks.md.
- Referencias: diseño D0 en plan.md; TASK-021; DOC-004.

### SFM-DEL-003 — Fase sólo documental

- Tipo EARS: State-driven.
- Declaración: **WHILE el SDD no esté aprobado expresamente, THE SYSTEM SHALL limitar las escrituras al expediente documental autorizado.**
- Fuente: O§1,29; A. Prioridad: P0.
- Justificación: Respeta la puerta de aprobación explícita antes de implementar.
- Criterios de aceptación: Sin código funcional, tests nuevos, instalaciones, entrenamiento, MemoryBank/Rules/CI/env.
- Método de verificación: DOC-004; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-001 en tasks.md.
- Referencias: diseño D0 en plan.md; TASK-001; DOC-004.

### SFM-DEL-004 — Operaciones Git posteriores autorizadas

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF no hay aprobación expresa para commit, push o PR, THEN THE SYSTEM SHALL conservar la entrega local sin ejecutar esas operaciones.**
- Fuente: O§27; A. Prioridad: P0.
- Justificación: Mantiene la entrega revisable dentro del alcance y las autorizaciones del propietario.
- Criterios de aceptación: Estrategia futura documentada, ninguna operación externa inferida.
- Método de verificación: DOC-001; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-023 en tasks.md.
- Referencias: diseño D8 en plan.md; TASK-023; DOC-001.

### SFM-DEL-005 — Preparación revisable

- Tipo EARS: Event-driven.
- Declaración: **WHEN finalice la fase documental, THE SYSTEM SHALL informar rama, baseline, conteos, prioridades, riesgos y preparación para implementar.**
- Fuente: O§29. Prioridad: P1.
- Justificación: Mantiene la entrega revisable dentro del alcance y las autorizaciones del propietario.
- Criterios de aceptación: Resumen verificable distingue implementación verificada, supuesto K2=R² y decisiones externas pendientes.
- Método de verificación: DOC-003; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-001 en tasks.md.
- Referencias: diseño D0 en plan.md; TASK-001; DOC-003.

### SFM-DEL-006 — Entrega futura sin bloqueos ocultos

- Tipo EARS: Unwanted Behaviour.
- Declaración: **IF algún requisito obligatorio no está verificado, THEN THE SYSTEM SHALL impedir declarar completada la implementación.**
- Fuente: O§26; A. Prioridad: P0.
- Justificación: Evita declarar terminado un ejercicio con requisitos obligatorios pendientes.
- Criterios de aceptación: DoD individual, revisión validate-delivery, supuesto K2=R² y decisiones externas visibles.
- Método de verificación: DOC-002; revisión del artefacto descrito en la matriz de trazabilidad.
- Dependencias: Ninguna; prerrequisitos de TASK-023 en tasks.md.
- Referencias: diseño D8 en plan.md; TASK-023; DOC-002.

## Conteos

67 requisitos EARS: 35 P0, 32 P1, 0 P2. 23 tareas futuras: 9 P0, 14 P1, 0 P2.

## No funcionales, aceptación y dependencias

Reproducibilidad: SFM-REP; integridad/causalidad: SFM-DAT/SPL/LEA; seguridad/arquitectura/alcance: SFM-DEL; verificabilidad: SFM-TST/DOC. No se inventan SLA de latencia ni umbrales financieros. Todos son requisitos normativos EARS anteriores.

La aceptación **documental** requiere siete documentos completos, IDs/trazas coherentes, evidencia del dataset y baseline, decisiones abiertas visibles y ninguna implementación. La aceptación **futura** exige los criterios individuales de cada requisito y las 24 entradas DoD del checklist; K2 bloqueado impide cerrar esa implementación. Las pruebas no se consideran ejecutadas por estar especificadas.

Dependencias existentes: Python 3.12, proyecto uv central, pandas/NumPy/pytest; nuevas dependencias/packaging necesitan aprobación expresa de A antes de implementación. Dataset/briefing aportados están sin seguimiento y se preservan; inclusión futura en Git requiere decisión de entrega. No dependencia operativa de DB/API/Prefect para esta investigación offline.

## Riesgos y decisiones pendientes

[research.md](research.md) contiene R01–R07 y DEC-001–008 con prioridad, responsable y alternativa. Riesgos principales: 96 meses y warm-up reducen soporte; crecimiento fuera del rango de árboles; incertidumbre histórica dependiente; ingresos sintéticos sin validación real; variables contemporáneas no disponibles; Gini no equivale a detector de anomalías; el test de 24 meses tiene potencia estadística limitada. Ningún resultado positivo certifica viabilidad real.

Siguiente paso: revisión explícita del SDD; ratificar deps y decisiones de evaluación antes de ejecutar las fases afectadas. K2 no bloquea este diseño ni los componentes independientes, pero bloquea su propio test y la DoD final.


## Aprobación y estado de implementación — 2026-12-30

El propietario aprobó el comienzo con «bueno pues empecemos» y autorizó expresamente NumPy/scikit-learn/matplotlib y herramientas Jupyter dev en el proyecto uv central. La condición SFM-DEL-003 dejó de restringir la fase a documentación al llegar esta aprobación. Las exclusiones de apps/API/DB/telemetría/PHI/MemoryBank/Rules y operaciones Git protegidas siguen vigentes.

Se implementaron los módulos compactos y adaptador CLI, notebook, tests y reporte del plan. RF directo, nominal 90%, features y cuatro configuraciones se fijaron según SDD; no se ejecutó la opción híbrida ni se modificó el diseño después de observar holdout. El reporte presenta MSE USD² y NRMSE% con nombres diferentes; PSI regional N/A, sujeto a aceptación académica. K2 carece de definición: implementación completa/DoD permanecen BLOCKED. Ver validation-checklist.md para evidencia y disposición individual; la revisión documental PASS anterior no se reutiliza como PASS de implementación.


## DEC-001 — interpretación adoptada tras la implementación

La instrucción posterior «supongamos que es R2» autoriza usar K2=R² para este ejercicio. SFM-EVA-005 y TST-012 quedan definidos y verificados bajo ese supuesto. No se atribuye confirmación al curso ni se cambia la definición general del K2 bayesiano. La documentación y corridas previas que marcaban K2 como BLOCKED se conservan como historia; esta decisión las supera para el estado actual. El CSV/briefing original, MemoryBank/Rules, algoritmo, features y calibración permanecen intactos.


## Cierre técnico local y alcance de autorización

La instrucción «cierra y haz los commits» autoriza revisión completa y commits locales. No aprueba push/PR/merge/despliegue ni umbrales de Finanzas o aceptación académica. Todos los67 requisitos tienen disposición verificada en el checklist final; walk-forward y extensiones de imputación no habilitadas se identifican como condicionales sin ejecución. La ausencia de datos regionales se reporta, no se sustituye por75/25. MSE en USD²/NRMSE% y K2=R² mantienen definiciones explícitas y procedencia del supuesto. La viabilidad de negocio queda UNDETERMINED, como exige la investigación preliminar sin umbral establecido.

El diagnóstico exclusivo 2016–2023, cinco figuras estáticas,62 pruebas ML/159 de regresión y notebook ejecutado completan la evidencia. No hay modelo binario/cache ni datos de pacientes. Se versionan todas las fuentes sintéticas aportadas, cuatro corridas históricas de unos 3.4 MB, informe final, código, tests/notebook y SDD. Las corridas previas con K2BLOCKED siguen siendo historia, no el estado actual. Los manifiestos conservan el commit baseline y dirty status reales de su ejecución; los hashes permiten asociar el código exacto con los commits de entrega.
