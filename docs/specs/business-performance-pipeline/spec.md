# Spec — Business Performance Pipeline

## Ubicación vigente del ETL

Incremento autorizado posterior a PR9: la única implementación de extracción,
transformación, carga, subflows y worker está en
`data/pipelines/business_performance/src/healthcore_business_performance/`.
HTTP, permisos, DTO y modelos compartidos permanecen en la API central.
El adaptador HTTP delega en requests.monthly_pack/run_status/submit del paquete;
202 durable, tablas/KPI/contratos y mecanismos de recuperación se conservan.
Los estados de Git/ubicación anteriores son historia. Validación del incremento:
[etl-relocation-review](etl-relocation-review.md).

## Estado vigente de Parte3

**Parte3 implementada y validada en local para el perfil sintético ratificado:**
tres subflows reales con tasks existentes, recuperación/cancelación y pack mensual
Markdown desde publicaciones completas. Contratos/KPI/monedas deParte2 conservados.
Suite final1.028 PASS/0skips; enfocada22 PASS; diez casos nuevos como subconjunto del
full. [Revisión Parte3](part3-delivery-review.md) y [pack sintético](part3-board-pack-example.md).

Los estados anteriores deParte3 preparada/pendiente son historia. Push/PR conjunta
conParte2 al final, sin fusión ni despliegue automáticos. Gobernanza/aceptación
docente/producción separadas. Sin dashboard/UI o dependencias nuevas.

## Estado vigente — cierre técnico local

**Parte2 cerrada técnicamente para el perfil sintético ratificado; Parte3 preparada,
no implementada.** Suite final1.018 PASS/0skips, matriz de12criterios y12escenarios
con equivalencias explícitas. T16 validado localmente; T17 revisado y candidato Git
preparado, sin commit/push/PR. Aceptación docente y operación real separadas.

[Revisión final](part2-delivery-review.md) · [Matriz](part2-acceptance-matrix.md) ·
[Candidato Git](part2-git-preparation.md) · [Parte3](part3-preparation.md).

## Historia de la reconciliación e incrementos

Los estados/contadores fechados que siguen describen incrementos anteriores;
la referencia vigente es el cierre técnico de arriba. Se conservan los requisitos
y criterios originales y las revisiones/evidencias históricas.

Reconciliación documental: 2026-12-28. Rama `feature/business-performance-pipeline-design`, HEAD `b5d0fd3`, con `main` `576801f` integrado. **Parte 1 documentada; Parte 2 implementada parcialmente en el working tree y sin commit; Parte 3 pendiente.** Esta revisión modifica sólo documentación, no introduce funcionalidades ni concede aprobación de piloto o producción.

## Alcance y fuentes

B: `healthcore-BRIEFING.md` original del propietario, §§1–7. C: `CONTEXT.md`; A: `AGENTS.md`. U conserva la referencia histórica a la solicitud de diseño. E: código/configuración presentes y evidencias fechadas. Los identificadores, prioridades y enunciados EARS siguientes se conservan; esta reconciliación actualiza su estado, no rebaja aceptación.

El briefing exige el reporte mensual, cuatro KPI, tabla exacta, tres rutas, lectura de origen sin PHI ni FX. Prefect, leases, reapertura, polling y subflows pertenecen al diseño/ampliaciones posteriores; no todos son requisitos literales del briefing. `/telemetry/report` es un reporte técnico ya integrado, separado del mensual y fuera de las modificaciones de este hito. D01–D09 y AC01–12 permanecen en el diseño.

`IMPLEMENTED_LOCAL` significa código presente con evidencia previa del incremento; no indica commit ni aceptación completa. `PARTIAL` conserva pendientes. `DOCUMENTED` corresponde al alcance documental. La matriz de18 tareas añade detalle y evidencia.

[Diseño](../../../data/pipelines/PIPELINE_DESIGN.md) · [Plan](plan.md) · [Tareas](tasks.md) · [Estado](implementation-readiness.md).

## Requisitos EARS y trazabilidad

| ID | Descripción EARS | Prioridad | Fuente | Decisión / sección diseño | Criterio / método previsto |
|---|---|---|---|---|---|
| BPP-REQ-001 | The system SHALL produce the Monthly Clinic Supply Performance Report for Dr. Okonkwo and Claire with exactly Supply Cost per Clinic, Supply Consumption Volume, Critical Stockout Frequency and Expiry Risk Count. | P0 | B§1/2 | D01;§1/3 | AC01/03: revisión del briefing y golden con exactamente cuatro KPI |
| BPP-REQ-002 | The system SHALL aggregate one row per clinic_id and UTC calendar month, retain country and USD/GBP separately, and reconcile consumption by department without changing that grain. | P0 | B§2/4/5/7 | D02;§3/6 | AC01/03: UNIQUE clínica-mes, suma de dos departamentos y cero FX |
| BPP-REQ-003 | WHEN a monthly reporting period closes THE system SHALL make a complete pack available by the first working day of the next month under the approved business calendar. | P0 | B§1; U§4 | D09;§11 | AC01/07: calendario aprobado, cobertura y prueba del plazo mensual |
| BPP-REQ-004 | The system SHALL derive v1 KPIs only from telemetry_events events inbound_order_created, outbound_order_created, stock_threshold_triggered and supply_expiry_flagged. | P0 | B§3 | D01;§4 | AC02: rechazar tipos extra y alias sin aprobación; fixtures de contrato |
| BPP-REQ-005 | WHEN an inbound purchase event is selected THE system SHALL require clinic, country, exact total cost and matching currency before including its cost. | P0 | B§3/4/7 | D01;§3/4 | AC02/03: 10.25+20.50=30.75; coste ausente impide publicar |
| BPP-REQ-006 | The system SHALL extract a consistent read-only snapshot, persist its complete manifest, and detect source changes without assuming ingestion timestamps or CDC. | P0 | U§4/5; E | D05;§4/7.5 | AC06/09: detectar eventos tardíos, modificados y eliminados en snapshot |
| BPP-REQ-007 | IF source activity or coverage cannot be reconciled THEN the system SHALL retain the last valid publication and mark the requested period incomplete rather than publish zero activity. | P0 | U§4/5; B§2 | D05/06;§3/8 | AC07: actividad con cero eventos produce Incomplete; destino intacto |
| BPP-REQ-008 | WHEN copies share a trusted source instance and eventId THE system SHALL count identical content once and reject conflicting content pending an approved correction. | P0 | U§4/5; E | D01/05;§7.1 | AC04: mismo hash no cambia KPI; contenido conflictivo bloquea carga |
| BPP-REQ-009 | The system SHALL calculate deterministic clinic-month totals using exact cost arithmetic, one canonical stockout crossing per episode and distinct flagged batches per clinic-month. | P0 | B§2/4; U§4 | D02/03;§7.2 | AC03/04: orden aleatorio conserva hash; pruebas de episodios y lotes |
| BPP-REQ-010 | WHEN loading is retried THE system SHALL replace values by unique clinic_id and month_start and publish only a fully validated transaction, yielding the same KPIs as a clean execution. | P0 | B§5; U§4/5 | D06;§6/7.3 | AC05: 1.412/847/retry produce 1.412 claves y el hash de una carga limpia |
| BPP-REQ-011 | WHEN late supply events affect recent closed months THE system SHALL recalculate the affected month within the configured reopening window and retain correction lineage. | P1 | U§4/5 | D09;§7.4 | AC06: mes del hecho corregido; parent_run_id y versión presentes |
| BPP-REQ-012 | IF source content or its clinic-month membership changes THEN the system SHALL detect the change, reconcile both old and new groups, and request explicit backfill for periods outside automatic reopening. | P0 | U§4/5 | D05/09;§7.5 | AC06: mover clínica/mes afecta ambos grupos; backfill fuera de ventana |
| BPP-REQ-013 | WHILE a run is active THE system SHALL persist its status, phase, heartbeat, input/output counts, version and lineage without exposing raw payloads or secrets. | P1 | U§4 | D06/07;§8 | AC07/09: campos, heartbeat y errores sanitizados durables |
| BPP-REQ-014 | IF a process fails or a commit result is unknown THEN the system SHALL recover from verified durable checkpoints and confirm publication through run status, generation and output hash before returning success. | P0 | U§4/5 | D06;§9 | AC05/09: reinicio y commit ambiguo no producen falso éxito |
| BPP-REQ-015 | WHILE runs overlap on a logical country-month window THE system SHALL enforce atomic exclusion with ownership and fencing, preventing an older run from overwriting a newer publication. | P0 | U§4/5 | D07;§10 | AC08: carreras y lease obsoleto permiten una sola publicación |
| BPP-REQ-016 | The system SHALL orchestrate business_performance_flow with extract_business_events, transform_business_metrics and load_business_metrics and map Prefect completion to durable publication. | P1 | U§4 | D08;§11 | AC09: estados del flow coherentes con publicación persistida |
| BPP-REQ-017 | WHEN an authorized manual request is accepted THE system SHALL persist a uniquely keyed pending run and return HTTP202 without waiting for ETL completion. | P1 | B§6; U§4 | D04/07;§12 | AC10: 202 y Location; solicitud durable y replay/409 verificados |
| BPP-REQ-018 | The system SHALL expose the three briefing reporting routes through the existing central FastAPI application and delegate ETL and reads outside HTTP routers. | P1 | B§6; A; U§4 | D04/08;§12 | AC10: rutas exactas, imports válidos y último mes completo |
| BPP-REQ-019 | IF a required field, unit, identity, period, currency or reconciliation is invalid THEN the system SHALL block the affected publication with a sanitized diagnostic and shall not silently coerce or omit its required contribution. | P0 | B§3/4/7; U§4 | D01/06;§13 | AC02/07: NaN, campos ausentes, overflow y clínica desconocida impiden publicar |
| BPP-REQ-020 | The system SHALL enforce existing Bearer authentication and explicitly approved reporting read/run/backfill authorization with separate regional source-reader, reporting-writer and API-reader credentials. | P0 | C; A; B§7; U§4 | D04/07;§12/14 | AC10/11: 401/403 y aislamiento; origen read-only y permisos aprobados |
| BPP-REQ-021 | The system SHALL exclude patient identifiers, diagnoses and real or simulated PHI from all pipeline inputs selected for processing, outputs and logs, and require governance review for retention, audit and international access. | P0 | B§7; C; A | §14 | AC11: inspección allowlist sin PHI y evidencia de revisión de retención |
| BPP-REQ-022 | The system SHALL preserve telemetry capture, event contracts, technical-report handlers and analysis code without implementing or repairing them in Part1. | P0 | B§7; U§4/6 | §2/12 | AC12: diff documental sin cambios de código; reporte técnico existente preservado |
| BPP-REQ-023 | WHERE subflows are introduced in Part3 THE system SHALL reuse stable SnapshotRef, OutputRef and RunContext transformation contracts. | P1 | U§4/16 | D08;§11/16 | AC09: mismas pruebas de contratos antes y después de subflows |
| BPP-REQ-024 | The system SHALL deliver Part1 as reviewed Markdown design, specification, plan and pending implementation tasks without installing dependencies or modifying applications, migrations, protected context or infrastructure. | P0 | U§0/6/7; A | §16 | AC12: revisión de Markdown, enlaces, trazabilidad y diff autorizado |

## Estado observado por requisito

| ID | Estado | Evidencia / pendiente |
|---|---|---|
| BPP-REQ-001 | IMPLEMENTED_LOCAL | metrics.py/publication.py: cuatro KPI; aceptación del conjunto pendiente. |
| BPP-REQ-002 | IMPLEMENTED_LOCAL | metrics.py y 0022: clínica-mes, reconciliación departamental y monedas separadas. |
| BPP-REQ-003 | PARTIAL | calendar.py/scheduler.py: sólo 2027; calendario corporativo, cobertura y SLA completos pendientes. |
| BPP-REQ-004 | IMPLEMENTED_LOCAL | source_closure.py/extraction.py: whitelist de los cuatro tipos; productores ya en Git. |
| BPP-REQ-005 | IMPLEMENTED_LOCAL | metrics.py: Decimal exacto y validación de coste/moneda. |
| BPP-REQ-006 | IMPLEMENTED_LOCAL | extraction.py: snapshot RO, manifiesto y comparación; correcciones completas enREQ 012. |
| BPP-REQ-007 | IMPLEMENTED_LOCAL | source_closure.py/publication.py: Incomplete conserva última válida; controles sintéticos explícitos. |
| BPP-REQ-008 | IMPLEMENTED_LOCAL | source_closure.py: dedup y rechazo de hash conflictivo. |
| BPP-REQ-009 | IMPLEMENTED_LOCAL | metrics.py: lotes/episodios distintos, orden y hashes deterministas. |
| BPP-REQ-010 | IMPLEMENTED_LOCAL | AC05/E1:1412/847 de staging de entradas, retry/hash limpio y publicación atómica con grain correcto; equivalencia explícita en matriz final. |
| BPP-REQ-011 | IMPLEMENTED_LOCAL | Reapertura/backfill y revisiones explícitas por hash ratificadas; linaje conservado y origen intacto. |
| BPP-REQ-012 | IMPLEMENTED_LOCAL | Revisiones verificadas corrigen mes/clínica/coste en ambos grupos; cambios no corroborados permanecen Incomplete. Sin anulación/FX/escritura de fuente. |
| BPP-REQ-013 | IMPLEMENTED_LOCAL | 0025/observability: heartbeat durable, correlación Prefect y diagnóstico con fases/conteos/versiones/hashes de checkpoints verificados. Sólo perfil sintético. |
| BPP-REQ-014 | IMPLEMENTED_LOCAL | Checkpoints/marker durables y guard contra falso Completed; orchestration-delivery-review.md. |
| BPP-REQ-015 | IMPLEMENTED_LOCAL | publication.py/jobs.py: leases/fencing y arbitraje de ventanas. |
| BPP-REQ-016 | IMPLEMENTED_LOCAL | orchestration.py: flow con tres tasks UUID-only; deployment compartido pendiente. |
| BPP-REQ-017 | IMPLEMENTED_LOCAL | router/service/jobs:202 durable e Idempotency-Key; replay/409. |
| BPP-REQ-018 | IMPLEMENTED_LOCAL | router.py/main.py: tres rutas y polling en API central. |
| BPP-REQ-019 | IMPLEMENTED_LOCAL | source_closure.py/metrics.py: calidad y publicación bloqueada ante errores. |
| BPP-REQ-020 | PARTIAL | policies.py: roles/scopes sintéticos; identidades separadas operativas pendientes. |
| BPP-REQ-021 | PARTIAL | Allowlist sin PHI; revisión real de Claire/retención/acceso internacional pendiente. |
| BPP-REQ-022 | DOCUMENTED | Reconciliación sólo documental; /telemetry/report y analysis.py integrados y preservados. |
| BPP-REQ-023 | IMPLEMENTED_LOCAL | Tres subflows reutilizan UUID/contexto de negocio y SnapshotRef/OutputRef verificados; core IO/DTO/hash y pack mensual preservados. |
| BPP-REQ-024 | DOCUMENTED | Parte 1 documental preservada; código posterior identificado como alcance separado. |

## Gate de aceptación

Parte 1 conserva 16 secciones,24 requisitos y 18 tareas trazables. El diseño original se revisó en `delivery-review.md`; su baseline16 de diciembre es histórica. Esta reconciliación se revisa en `reconciliation-review.md`. Parte 2 no se declara terminada por disponer de 983 tests históricos: faltan aceptación AC01–12, correcciones completas, evidencia literal de retry y cierre Git. Parte 3 sigue pendiente.

No se modifica Memory Bank, Rules, briefing, código, dependencias, migraciones ni infraestructura. La ratificación sintética de calendario/semántica no acredita gobernanza real. El criterio histórico deREQ 022 sobre ausencia del reporte describe la baseline: en la base actual la aceptación verifica su existencia y preservación, sin modificarlo. Los contratos públicos permanecen intactos.

## Estado vigente tras T14

T14 implementado localmente para el perfil sintético ratificado: tres tareas,
recuperación, renovación/heartbeat durable y correlación con Prefect. Diagnóstico
interno por entorno/país, con checkpoints verificados, conteos, versiones/hashes
y marker; metadata Completed sin publicación no confirma éxito. Las menciones
anteriores de correlación pendiente son historia del incremento de liveness.

Suite final: **1.014 pruebas, cero fallos/errores/skips**. Cinco casos nuevos en
observability-tests.xml son un subconjunto del full, no otra ejecución. La enfocada
inicial21 PASS precede los campos finales de heartbeat/versiones. Evidencia y
límites: [observability-delivery-review.md](observability-delivery-review.md).
T16 matriz de aceptación global, T17 revisión final/Git y T18 Parte 3 siguen
pendientes. Calendario 2027 conservado; sin migración compartida, commit o push.
