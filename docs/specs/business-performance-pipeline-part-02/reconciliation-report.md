# Informe de reconciliación — Parte 2

[Oficial íntegro](official-statement.md) · [SPEC](spec.md) · [PLAN](plan.md) · [TASKS](tasks.md) · [RTM](traceability-matrix.md).

# # Baseline y método

Inspección del 2026-12-29: rama `main`, HEAD `6e84af8`, upstream `origin/main` local con0ahead/0behind. No se hizo fetch: no se afirma actualidad del servidor remoto. Working tree inicial: sólo `?? healthcore-BRIEFING.md`, sin staged/unstaged tracked. Se conserva ese archivo íntegro, sin staging. La rama sugerida `feature/business-performance-pipeline-resilience` no existe en las referencias inspeccionadas; no creada. El nuevo expediente es el único cambio de esta sesión.

`git merge-base --is-ancestor 1e419e4 HEAD` y lo mismo para `576801f`: exit0. Parte1 y telemetría corregida están guardadas. `git log`: PR9 `67420af` incorpora Partes2/3; PR10 `6e84af8` integra trasladoETL `6f4c9c1` y revisión `c27b59a`. La rama histórica feature/business-performance-pipeline-design está en13e5090; no rebasar/mezclar cambios del usuario ni tomar su estado anterior como código ausente.

La petición adicional del usuario declara el adjunto fuente oficial y autoriza copiarlo íntegramente. También fija auditoría incremental, conservación de Parte3 y resolución previa de caducidad. No concede código/commit/dependencias/infra. El adjunto se conserva byte a byte en official-statement.md, sin añadir prefacio. Clasificación por requisito en SPEC y por cada sección/checklist en RTM; las etiquetas no sustituyen pruebas de ejecución.

# # Fuentes consultadas y discrepancias históricas

Orden inicial: CONTEXT, AGENTS, product-context, technology-stack, current-state; después memory-bank/README y conventions, Rules/README y Rules01/07/09 activas;02/03/04/05/08 contrastadas según documentación y componentes futuros. Rule06 sin cambios de incidencias. No runtime de activación automática verificado; se leyeron explícitamente. skills/README y validate-delivery leídos; skill de revisión se aplica al finalizar documentos.

README raíz/docs/services/central-api, pipelines/business_performance/reporting; convenciones y documentos de traslado del monorepo/ETL. No hay data/README.md: usar README de pipelines/raw/process/eval existentes. Los README de plantilla y MemoryBank dicen cosas obsoletas (sin API/inventario/telemetría; backend/frontend históricos). Código presente y current-state prevalecen para estado; no editar esas fuentes. Existe uis/website en checkout, aunque AGENTS/skill mencionan ausencia histórica; no afecta este alcance documental.

Entrada de negocio: briefing raíz es Data Pipelines, NO Telemetría. Briefing de Telemetría está embebido en docs/telemetry/ejercicio01.md §§1–6; enumera cinco eventos (incluye direct_stock_edit_rejected) y no el modelo del pipeline. El pipeline sólo usa cuatro. Los ejercicios01–04, telemetry-plan, event-schemas.json39legacy y supply-event-schemas.json5canónicos1.4.0 se contrastan con remediación/decisions/business-data-readiness/source-completeness. No crear alias completed->created ni añadir eventos al ETL.

Parte1: PIPELINE_DESIGN y spec/plan/tasks, delivery/reconciliation/implementation-readiness; ratificaciones sintéticas de calendario/permisos/revisiones y matrices/revisiones Parte2/3/traslado. Sus bloques 'sin commit', 'Parte3 pendiente' y contadores983/1018/1028 son historia, no estado vigente. Actual ubicación en diseño y código coincide: ETL en data y HTTP en API central.

Código contrastado: pyproject/uv.lock central, app/main y db/session, auth/dependencies, telemetry/models/repository/analysis/report/router/source_closure/supply_schemas, reporting/router/schemas/policies/models y package extraction/metrics/transformation/publication/orchestration/local_runner/observability/jobs/requests. Migraciones0014–0025, en particular0024/0025; tests existentes de métricas, telemetry/report, schema/ETL/API/observability/subflows/board_pack y harness aislado. No se consultaron valores de .env ni datos de pacientes.

# # Matriz de reconciliación

| Referencia | Requisito original | Estado actual | Evidencia | Discrepancia | Impacto | Resolución propuesta |
|---|---|---|---|---|---|---|
| R01 O§3/27; D histórico | Partir de diseño Parte1 y correcciones guardadas | COMPLIANT por inspección | Ancestros1e419e4/576801f, HEAD6e84af8 y PR9/10 | P3: el baseline ya incluye Partes2/3, no sólo Parte1 | Reconstruir causaría duplicación/regresión | Auditoría independiente y rama propuesta desde HEAD; conservar historia |
| R02 O§16/26 | data/pipelines/pipeline.py y comando raíz | NOT IMPLEMENTED | Archivo ausente; local_runner/main y reporting-orchestrate presentes | P1: CLI existente es worker/plan, no comando exigido | Evaluación literal y resultado finito no cubiertos | Entry point fino + CLI reutilizable, mismo dispatcher/flow; T11 |
| R03 O§13/26 | cache_key_fn, expiración1h y reuse entre runs | NON-COMPLIANT | orchestration TASK_OPTIONS:NO_CACHE/persist_result=False; local_runner home temporal | P1: checkpoints PostgreSQL no son caché Prefect requerida | Checklist incumplido; misma ventana con contenido nuevo exige invalidación | Task cálculo sin escrituras; clave completa y metadata/result storage estable regional; G2/T08 |
| R04 O§12.3/26 | Task no crítica con return_state=True y error durable | NOT IMPLEMENTED | Hay return_state=True para subflows/flow críticos, sin task opcional | P1: no equivalencia funcional | Fallo parcial secundario no acreditado | Snapshot agregado posterior al marker e inspección de task state; auxiliar interno; T07/T10 |
| R05 B§2/4; D§3; O§5/11.3; instrucción adicional8 | B§4 cuenta supply_expiry_flagged; D cuenta lotes distintos | BLOCKED | metrics._calculate usa lots[clinic].add(props.lot_id) y len; validación semántica previa | P0: dos definiciones no equivalentes fuera de invariante1flag/lote/mes | Resultado de negocio/aceptación puede divergir; no cambio editorial | D2-05: resolver y aprobar interpretación/contrato antes de cambiar fórmula; T02 |
| R06 B§1; O§16; D§11 | Mensual, primer laborable; sin args ventana por defecto | PARTIALLY COMPLIANT | Perfil autorizado reference2027; metrics.start.year!=2027 rechaza; local_runner.plan 2026 bloquea | P1: fecha actual2026 y otros años no soportados | CLI sin args hoy no puede producir publicación válida | Mantener límite y salida2; para ampliar2026/2028 requerir calendario/cobertura aprobados separados |
| R07 O§11.4; B§5 | Destino diez columnas y UNIQUE clínica-mes | COMPLIANT por inspección; runtime NOT VERIFIED | Modelo y0024 normalizan TEXT/NUMERIC/counts; linaje auxiliar | P3: bloques antiguos describen0022con14columnas | Diagnóstico histórico confunde esquema activo | No nueva migración destino; verificar PG aislado y conservar histórico |
| R08 O§12.1/12.2 | Retry selectivo de transitorios, no permanentes | PARTIALLY COMPLIANT; cláusula permanente NON-COMPLIANT | retry_transient devuelveTrue ante Exception salvo PipelineIncomplete; request falla RuntimeError config; retries2[1,5] | P1: errores permanentes pueden reintentarse y hay doble capa3x3 | Retrasos/reintentos inútiles y diagnóstico pobre | Tipar causa antes de envolver, documentar techo9task-intentos y probar; T07 |
| R09 O§11.2/18 | Límites de lectura/rendimiento medible | PARTIALLY COMPLIANT | _snapshot materializa; DDEP08 admite bounds operativos pendientes | P1: sin límite efectivo de volumen | Memoria y cierre mensual incompleto al truncar | Diseñar cap efectivo en mismo snapshot, sin editar telemetría; si imposible dependencia separada; T04 |
| R10 O§15 | Errores/metadata obligatoria incluso fallo parcial | PARTIALLY COMPLIANT | Requests/executions/marker y timestamps presentes; sin metadata opcional/cache/origin | P1: diagnóstico nuevo no cabe en schema cerrado | No añadir warning HTTP ni perder fallo en rollback | Auxiliar de ejecución separado y G2; límites de caída total explícitos; T10 |
| R11 O§7/17; D vigente | services/reporting y extracción/transform fuera del router | COMPLIANT por inspección | Central app.reporting, paquete data instalado/Hatch force-include | P3: rutas lógicas del ejercicio no son literales del monorepo | Crear segunda API o código data/process contradice traslado/Rules | Reutilizar arquitectura aprobada; ninguna reubicación nueva |
| R12 O§20/21/26; usuario | Pruebas/evidencias y Parte3 intacta | NOT VERIFIED para runtime actual; histórico inspeccionado | XML final de traslado y tests existentes, pero no nueva ejecución | P1: no evidencia nueva de cache/optional/CLI y aceptación actual | Conteos anteriores no prueban requisitos nuevos | RTM de91IDs, ampliar sólo gaps y pruebas necesarias; no asumir dashboard visual existente |

# # Caducidad: dos definiciones, código e impacto

B§2, texto exacto: **“How many supply batches at a clinic were flagged as approaching their expiry date during the month.”** B§4, texto exacto: **“expiry_risk_count — Expiry Risk Count: count of supply_expiry_flagged for the month”**. D§3: **“Número de lotes distintos marcados ese mes, COUNT(DISTINCT lot_id) por clínica, según D03 sintética”**. Es discrepancia entre redacción semántica de lotes y instrucción de agregado de eventos; no corregir B/D silenciosamente.

Implementado: metrics acumula `lots[clinic].add(props.lot_id)` y asigna `len(lots[clinic])`. Antes deduplica eventId y semantic key. source_closure.semantic para caducidad usa tipo+clínica+producto+lote+mes; contenido distinto bajo esa clave bloquea. Un lote asociado a productos distintos produce LOT_PRODUCT_CONFLICT. Productor canonical y ratificación previa buscan una primera bandera clínica/lote/mes. Esos guardrails pueden impedir que un dataset discrepante llegue a publicación; no probar la equivalencia sólo porque el golden actual da1.

| Dataset sintético de comparación, una clínica/mes | COUNT flags tras dedup eventId | COUNT DISTINCT lot_id | Runtime actual / alcance |
|---|---|---|---|
| e1/loteA y e2/loteB válidos |2|2|Equivalentes bajo catálogo/control válidos |
| Dos copias idénticas e1/loteA |1|1|Dedup antes de ambos agregados; contar filas físicas2 sería incorrecto |
| e1/loteA y e2/loteA con observaciones diferentes |2|1|Comparación de fórmulas; mismo producto/mes genera conflicto semántico y puede bloquear, NO asumir que hoy publica1 |
| e1/loteA y e2/loteA con productos diferentes |2|1|Runtime rechaza LOT_PRODUCT_CONFLICT; no fixture válido de negocio |
| Sin flags y cobertura independiente completa |0|0|Cero sólo con evidencia de cobertura; ausencia sin cobertura ->Incomplete |
| loteA en enero y febrero |1cada mes|1cada mes|Mes del hecho; no DISTINCT global intermensual |

Los ejemplos son cálculo independiente de expresiones, no ejecución ni autorización de datos imposibles. P0 porque resolver count vs distinct cambia significado/validación ante flags distintos de un lote. Ratificaciones sintéticas históricas se conservan y no se vuelven a pedir como si fueran inexistentes; la nueva instrucción exige resolver expresamente esta discrepancia detectada.

D2-05 ofrece dos resoluciones reviewables: (A) ratificar lote único y documentar que COUNT de flags canónicos es equivalente sólo bajo invariante demostrada1flag/lote/clínica/mes; mantener código, agregar prueba/clarificación; (B) ratificar count de flags/eventos como regla, evaluar cambio mínimo en cálculo/QA y efectos Parte3, sin modificar productores/telemetría ni tratarlo como editorial. Recomendación A concuerda con B§2 y política sintética previa; sigue pendiente de aprobación de la discrepancia. Si se necesita cambiar contratos de origen, queda fuera del alcance autorizado, dependencia separada.

# # Decisiones propuestas y gates

| ID | Decisión | Estado / autorización |
|---|---|---|
| D2-01 | Task pura cacheable, índice y resultados Prefect persistentes en runtime local regional | PROPOSED; G0+G2config/almacenamiento. Viabilidad cross-process requiere prueba Prefect3.9.5 |
| D2-02 | Task opcional de resumen y auxiliar diagnostics sin nuevo enum público | PROPOSED; G0+G2almacenamiento/auditoría; Claire si impacto de retención/privacidad real |
| D2-03 | Entry point raíz reutiliza CLI/dispatcher y salidas0/1/2; país explícito/config regional | PROPOSED; G0 y autorización concreta de configuración si cambia; no .env en esta sesión |
| D2-04 | Retry sólo causas tipadas transitorias, conservar valores locales1/5 y retries2 | PROPOSED; G0; errores permanentes sin retry; prueba techo de capas |
| D2-05 | Caducidad count flags vs lotes, bajo ratificación explícita del conflicto | OPEN / P0; bloqueo de fórmula y aceptación completa |
| D2-06 | Bounds de extracción dentro de mismo snapshot sin editar telemetría | PROPOSED; validar posibilidad de adaptador; dependencia separada si requiere cambio de fuente |
| D2-07 | Mantener2027 sintético; ampliar años sólo con calendario/cobertura aprobado | EXISTING_SCOPE; ampliación OPEN por separado; no simular fechas operativas |
| D2-08 | Conservar contratos API/Parte3 y almacenar diagnóstico opcional sólo interno | PROPOSED; sin nuevos contratos públicos; si son necesarios autorización separada |

# # Riesgos y preparación

No nuevos eventos/fórmulas/tablas de negocio se inventan. Fuente histórica sin coste/departamento/lote/cobertura queda Incomplete; ni ledger/outbox/scanner prueban cierre mensual automáticamente. Defecto de fuente que impida KPI se registra aparte, nunca se arregla aquí. Controles sintéticos permiten pruebas, no certificación real de12clínicas. Revisión de Claire, retención reporting/cache y acceso internacional reales siguen abiertos; no atribuir a Claire aprobación ni título corporativo distinto de CONTEXT.

P0 abierto: R05/D2-05. P1 abiertos: R02/R03/R04/R06/R08/R09/R10/R12. P2 propuesto: diagnóstico cache_hit/origin adicional; no SLA nuevo. P3: R01/R07/R11 y documentación histórica. P0 no significa defecto clínico observado: es bloqueo de definición para conformidad del ejercicio. La metadata no puede escribirse durante caída total de PG; aceptar estado pendiente y recuperación, no prometer observabilidad perfecta.

**BLOCKED para conformidad completa de implementación** hasta resolver D2-05. Los91requisitos cubren el ejercicio; las tareas futuras sólo remediaciones/pruebas/docs. SDD documental separado validable; G0/G2 y validaciones faltantes condicionan desarrollo. No se ejecuta implementación ni se declara runtime nuevoPASS. Parte3 conserva subflows/board_pack, sin evidencia de dashboard visual que deba reconstruirse.

# # Integridad y estadísticas documentales

Enunciado oficial y adjunto original: SHA256 `06712a615258a18782085c83429d4d528424d7f50b43da63ecd3fd413b6491bd`, igualdad byte a byte. Briefing preexistente conservado: SHA256 `81a5a688dd280ee11a975e7862d6d533ab8f8b9a58ead4ffaee404e358b945da`. No se incorpora a staging ni se modifica.

91 requisitos EARS: ARC8, EXT9, TRF9, LOD5, RES9, CCH8, IDM7, MET8, CLI6, API7, SEC5, REG4, TST6. Prioridades: P0=51, P1=39, P2=1. Tipos: Ubiquitous52, Event-driven22, State-driven2, Unwanted behaviour12, Optional feature1, Complex2. Estados baseline: COMPLIANT18, PARTIALLY COMPLIANT4, NON-COMPLIANT4, NOT IMPLEMENTED15, NOT VERIFIED48, BLOCKED2 (caducidad y gobierno real condicionado al uso).

18 tareas, todas detalladas; ninguna reconstrucción de capacidad conforme. Cobertura: 27/27 secciones, 19/19 ítems literales del checklist§26, cinco fases evaluables y F00–F08, 91/91 IDs con método/prueba/tarea. Es cobertura documental100%, no aprobación funcional100%. El XML histórico etl-relocation-full-tests.xml fue inspeccionado:1028testcases,0failure/0error/0skipped; no se reejecutó y no prueba deltas ausentes.


## Revisión posterior vigente —2026-12-30

Este contenido conserva el baseline/historia. La ratificación y autorización posterior cierran G1/G2; ver [conformidad vigente](current-compliance.md), [autorización](authorization-2026-12-30.md) y [revisión del incremento autorizado](resilience-delivery-review.md). Los estados anteriores no describen el runtime actual. Se mantiene la limitación de calendario2027 y el alcance exclusivamente sintético.
