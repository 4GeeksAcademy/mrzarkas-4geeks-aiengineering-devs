# Requirements Traceability Matrix — Parte 2

[SPEC](spec.md) · [TASKS](tasks.md) · [Oficial](official-statement.md).

Cobertura documental completa del enunciado confirmado: todas sus27secciones, cinco fases evaluables de§21, F00–F08 de§23 y19ítems del DoD/checklist§26. La cobertura documental no significa conformidad de runtime. Cada uno de los91IDs tiene prueba/comprobaciónV y tarea asociada; la evidencia esperada no es evidencia ejecutada.

# # Auditoría de cada cláusula oficial

IDs abreviados en esta tabla añaden el prefijo BPP2-. Cada test individual y tarea se resuelve en la matriz exhaustiva siguiente. Los estados compuestos indican cobertura parcial de una sección; los requisitos individuales conservan su propia clasificación.

| Requisito del ejercicio | Documento fuente | ID EARS | Estado de conformidad | Evidencia / limitación |
|---|---|---|---|---|
| O§1: Rol y alcance SDD | official-statement.md §1 | ARC-008,TST-005 | COMPLIANT | Documentación exclusiva; roles de análisis, sin funcionalidad nueva |
| O§2: Contexto/rules/arquitectura/skills | official-statement.md §2 | SEC-004,TST-005 | COMPLIANT | READ obligatorio y fuentes en reconciliación |
| O§3: Git/Parte1/base/branch/remoto | official-statement.md §3 | TST-006,SEC-004 | COMPLIANT | Ancestros/status/refs inspeccionados; rama propuesta, no checkout |
| O§4: Documentación entrada/implementación | official-statement.md §4 | ARC-001,ARC-002,TST-005 | COMPLIANT | Inventario de fuentes; briefing telemetría embebido distinguido |
| O§5: Matriz reconciliación/KPI/contratos/discrepancias | official-statement.md §5 | TRF-004,TST-005 | BLOCKED | MatrizR01–12 completa; R05 requiere decisión antes de fórmula |
| O§6: ETLresiliente/CLI/API/Parte3 | official-statement.md §6 | EXT-001,TRF-001,LOD-002,RES-001,CCH-001,MET-001,CLI-001,API-001 | PARTIALLY COMPLIANT | ETL/API presentes; cache/taskopcional/CLI ausentes; runtime no verificado |
| O§7: Ubicación y responsabilidades | official-statement.md §7 | ARC-001,ARC-002,ARC-006 | COMPLIANT | Traslado vigente aprobado; data/process datasets; HTTPcentral |
| O§8: TelemetríaRO/intacta/regresión | official-statement.md §8 | EXT-001,REG-001,REG-002 | NOT VERIFIED | Código/diff actual intactos; test RO/regresión nuevo pendiente |
| O§9: PostgreSQL equivalente a Supabase | official-statement.md §9 | ARC-007,LOD-001 | COMPLIANT | Infra existente y destino10columnas; integración runtime pendiente |
| O§10: uv/Python/Prefect/lock/no instalaciónSDD | official-statement.md §10 | ARC-003,ARC-008 | COMPLIANT | Python3.12/Prefect3.9.5/uvlock; no uvadd |
| O§11: Flow/tasks/extracción/KPI/carga | official-statement.md §11 | ARC-004,ARC-005,EXT-003,TRF-004,LOD-003 | PARTIALLY COMPLIANT | ETLpresente; opcional ausente y caducidadBLOCKED; tablasKPI/contrato |
| O§12: Errores/retry/taskopcional/return_state | official-statement.md §12 | RES-001,RES-002,RES-003,RES-004,RES-005,RES-006,RES-007,RES-008,RES-009 | PARTIALLY COMPLIANT | Retryexterno definido, clasificador defectuoso; taskopcionalNOT IMPLEMENTED |
| O§13: cache_key_fn/TTL1h/persistencia/invalidation | official-statement.md §13 | CCH-001,CCH-002,CCH-003,CCH-004,CCH-005,CCH-006,CCH-007,CCH-008 | NON-COMPLIANT | NO_CACHE y persist_resultFalse; diseño remediaciónG2 |
| O§14: Idempotencia/concurrencia/late/APIvsCLI | official-statement.md §14 | IDM-001,IDM-002,IDM-003,IDM-004,IDM-005,IDM-006,IDM-007 | NOT VERIFIED | Código/checkpoints/fencing presentes; tests actuales pendientes |
| O§15: Metadata obligatoria/observabilidad/rollback | official-statement.md §15 | MET-001,MET-002,MET-003,MET-004,MET-005,MET-006,MET-007,MET-008 | PARTIALLY COMPLIANT | Metadata crítica presente; optional/cache/origin falta; prueba pendiente |
| O§16: Script obligatorio/defaults/config/exit/docs | official-statement.md §16 | CLI-001,CLI-002,CLI-003,CLI-004,CLI-005,CLI-006 | NOT IMPLEMENTED | Entry point exacto ausente; worker reusable; docs futuras |
| O§17: Tresendpoints/contratos/async/auth | official-statement.md §17 | API-001,API-002,API-003,API-004,API-005,API-006,API-007,SEC-001 | NOT VERIFIED | APIpresente; inspeccióncontratos; HTTPactual no reejecutado |
| O§18: No funcionales medibles sin SLAinventado | official-statement.md §18 | EXT-007,IDM-001,SEC-002,TST-001 | PARTIALLY COMPLIANT | NFRen SPEC/PLAN; bounds pendiente, métricaQAnoSLA |
| O§19: EARS13categorías/6tipos/atributos | official-statement.md §19 | TST-005 | COMPLIANT | 91IDs con origen/aceptación/método/dependencia/prioridad y tipo |
| O§20: Unit/SQL/resiliencia/idempotencia/cache/API/regresión/E2E | official-statement.md §20 | TST-001,TST-002,TST-003,TST-004,REG-001,REG-003,REG-004 | NOT VERIFIED | Estrategia/documentación completa; ejecución futura |
| O§21: RTM5fases/checklist/origen | official-statement.md §21 | TST-005 | COMPLIANT | 91filas y todas secciones/checklist; fasesoficiales12/14/16/17 |
| O§22: SPEC/PLAN/TASKS/RTM/reconciliación independiente | official-statement.md §22 | ARC-008,TST-006 | COMPLIANT | Expediente nuevo, históricos intactos |
| O§23: F00–F08 y gates | official-statement.md §23 | TST-005 | COMPLIANT | 18tareas detalladas, remediación mínima/validación |
| O§24: Diseño aprobado/cambios controlados/CLIcadencia | official-statement.md §24 | CLI-006,TST-006,TRF-004 | COMPLIANT | Diseño conservado; T16ampliación controlada futura, fórmulaG1 |
| O§25: Fuera alcance/no reversiónParte3 | official-statement.md §25 | ARC-006,SEC-004,REG-002 | COMPLIANT | Sólo documentación; no dashboard ni código |
| O§26: DoD futuro completo | official-statement.md §26 | CLI-001,RES-001,CCH-001,TRF-004,TST-002 | BLOCKED | Checklist individual abajo; fórmula sin resolver y requisitos ausentes |
| O§27: Resumen/estado/finSDD/noimplementación | official-statement.md §27 | ARC-008,TST-005,TST-006 | COMPLIANT | Informe/estadísticas y preparaciónBLOCKED; no desarrollo |

# # Cinco fases evaluables y fases de implementación

| Fase evaluable O§21 | IDs EARS | Tarea / evidencia esperada |
|---|---|---|
|1Flows/tasks | ARC004–005,EXT001–009,TRF001–009,LOD001–005 | T04–06:decoradores/contratos/golden/SQL |
|2Resiliencia | RES001–009,CCH001–008 | T07–08:retry/optionalstate/cachecross-process |
|3Idempotencia | IDM001–007,LOD002–005,MET001–008 | T06/T09–10:unique/rollback/fence/meta |
|4Script | CLI001–006 | T11:python/uvdesde raíz y exitSQL |
|5Endpoints | API001–007,SEC001,REG003–004 | T12–14:HTTP/OpenAPI/Parte3 |

F00T01–02;F01T03;F02T04–06;F03T07–08;F04T09–10;F05T11;F06T12;F07T13–15;F08T16–18. Las fases12/14/16/17del enunciado son referencias de evaluación, no autorización de implementación.

# # Checklist oficial O§26, cada ítem literal

| # | Ítem oficial | ID EARS | Estado actual | Método / tarea |
|---|---|---|---|---|
| 1 | Exista data/pipelines/pipeline.py | CLI-001 | NOT IMPLEMENTED | ProcesoCLIraíz/T11 |
| 2 | Exista al menos un flow con tres tasks ETL | ARC-004,ARC-005 | COMPLIANT | Decoradores existentes inspeccionados; runtimeV/T15 |
| 3 | Exista al menos una task opcional | RES-001 | NOT IMPLEMENTED | Tasknueva/T07 |
| 4 | Se gestione explícitamente su estado mediante return_state=True | RES-002,RES-003 | NOT IMPLEMENTED | Invocación/inspeccióndetask/T07 |
| 5 | Las tasks externas tengan políticas de reintentos justificadas | RES-006,RES-007 | PARTIALLY COMPLIANT | Policyexistente/clasificadorpermanente/T07 |
| 6 | Una transformación tenga cache_key_fn y cache_expiration | CCH-001,CCH-002 | NON-COMPLIANT | NO_CACHE; taskcálculo/T08 |
| 7 | La caché sea funcional y esté probada | CCH-003,CCH-004,CCH-005,CCH-006,CCH-008,TST-003 | NOT IMPLEMENTED | DosprocesosPrefect3.9.5/T08/T15 |
| 8 | La carga sea idempotente | IDM-001,LOD-002 | NOT VERIFIED | SQLreplay/hashes/T06/T09 |
| 9 | Se registre la metadata obligatoria de cada ejecución | MET-001,MET-002,MET-003,MET-004,MET-005,MET-006 | PARTIALLY COMPLIANT | Metadataexistente/opcionalausente/T10 |
| 10 | El comando CLI funcione | CLI-001,CLI-002,CLI-005 | NOT IMPLEMENTED | Exit/SQL/marker/T11 |
| 11 | Existan los tres endpoints de reporting | ARC-001,API-001,API-002,API-003 | COMPLIANT | Routermontado; comportamientoHTTPNOT VERIFIED/T12 |
| 12 | Los contratos coincidan con el briefing | API-004,LOD-001 | COMPLIANT | DTO/serializer/0024inspeccionados; SQLHTTPactualpendiente |
| 13 | Los KPIs coincidan con sus definiciones oficiales | TRF-001,TRF-002,TRF-003,TRF-004 | BLOCKED | R05/D2-05; golden/T02/T05 |
| 14 | La tabla de destino coincida con el diseño | LOD-001,LOD-005 | COMPLIANT | Modelo/0024inspección; freshSQLNOT VERIFIED/T06 |
| 15 | La telemetría técnica permanezca intacta | REG-002,EXT-001 | COMPLIANT | Diff/hashactualdocumental; runtimeRONOT VERIFIED/T14 |
| 16 | Los tests de regresión sean satisfactorios | REG-001,REG-003,REG-004 | NOT VERIFIED | Reejecucióntelemetría/Parte3/T14 |
| 17 | La documentación se encuentre actualizada | CLI-006,TST-006 | PARTIALLY COMPLIANT | SDDactual; diseñousofuturo/T16 |
| 18 | Todos los requisitos oficiales estén cubiertos por evidencias verificables | TST-002,TST-005 | PARTIALLY COMPLIANT | Mapeo100%documental; ejecuciónactualfaltante/T15 |
| 19 | Se hayan respetado los gates de AGENTS.md | SEC-004,ARC-008 | COMPLIANT | SóloSDDautorizado; futuroG0/G1/G2 |

# # RTM exhaustiva de los requisitos EARS

O=obligatorio del ejercicio; B/D=heredado de Parte1; A/C=proyecto; R=derivado técnico de reconciliación. Propuestas de cache/optional/config no son autorizaciones; G0/G2 y D2-05 se registran en TASKS. V identifica escenario verificable; los nombres de archivos de tests son ubicaciones futuras/actuales, nunca ejecución implícita.

| Requisito del ejercicio | Documento fuente | ID EARS | Componente | Test | Tarea | Evidencia esperada |
|---|---|---|---|---|---|---|
| The system shall keep reporting HTTP operations in the existing central FastAPI application. | O§§6–10,24–25; A; D§5 | BPP2-ARC-001 | packaging/orchestration | V-ARC-001 | BPP2-T01 | Inspección: router montado en app/main.py; ningún servidor nuevo. |
| The system shall keep ETL implementation in the existing healthcore_business_performance package under data/pipelines. | O§§6–10,24–25; A; D§5 | BPP2-ARC-002 | packaging/orchestration | V-ARC-002 | BPP2-T01 | Inspección: única implementación en src; requests delega y no duplica ETL. |
| The system shall use Prefect major version 3 in the central API Python environment. | O§§6–10,24–25; A; D§5 | BPP2-ARC-003 | packaging/orchestration | V-ARC-003 | BPP2-T01 | pyproject Python >=3.12,<3.13 y uv.lock Prefect 3.9.5 coherentes. |
| The system shall retain business_performance_flow as the principal Prefect flow. | O§§6–10,24–25; A; D§5 | BPP2-ARC-004 | packaging/orchestration | V-ARC-004 | BPP2-T01 | Decorador @flow y función existentes; nombre registrado business-performance-flow. |
| The system shall retain independently decorated extraction, transformation and loading tasks. | O§§6–10,24–25; A; D§5 | BPP2-ARC-005 | packaging/orchestration | V-ARC-005 | BPP2-T01 | extract_task, transform_task, load_task; nombres registrados conservados. |
| The system shall preserve the existing Part 3 subflows and board-pack interfaces. | O§§6–10,24–25; A; D§5 | BPP2-ARC-006 | packaging/orchestration | V-ARC-006 | BPP2-T01 | Código presente; no reconstrucción ni reversión; regresión dinámica en REG. |
| The system shall reuse the existing PostgreSQL reporting infrastructure instead of requiring Supabase. | O§§6–10,24–25; A; D§5 | BPP2-ARC-007 | packaging/orchestration | V-ARC-007 | BPP2-T01 | SQLAlchemy/asyncpg y esquema reporting; sin SDK Supabase obligatorio. |
| The SDD delivery shall contain documentation only. | O§§6–10,24–25; A; D§5 | BPP2-ARC-008 | packaging/orchestration | V-ARC-008 | BPP2-T01 | Diff limitado al expediente nuevo y copia íntegra oficial; sin dependencias instaladas. |
| The pipeline shall access telemetry_events exclusively in read-only mode. | O§11.2; B§3; D§4 | BPP2-EXT-001 | extraction/source_closure | V-EXT-001 | BPP2-T04 | Transacción READ ONLY y prueba privilegios SELECT sin escrituras; fuente igual antes/después. |
| The extractor shall select only the four canonical event types defined by the pipeline briefing. | O§11.2; B§3; D§4 | BPP2-EXT-002 | extraction/source_closure | V-EXT-002 | BPP2-T01 | Whitelist inbound_order_created, outbound_order_created, stock_threshold_triggered, supply_expiry_flagged. |
| The extractor shall apply a UTC start-inclusive end-exclusive calendar-month window. | O§11.2; B§3; D§4 | BPP2-EXT-003 | extraction/source_closure | V-EXT-003 | BPP2-T01 | Predicados parametrizados timestamp >= start y timestamp < end. |
| The extractor shall obtain source events and coverage controls from one consistent regional snapshot. | O§11.2; B§3; D§4 | BPP2-EXT-004 | extraction/source_closure | V-EXT-004 | BPP2-T04 | PostgreSQL aislado REPEATABLE READ READ ONLY; ningún mix de snapshots. |
| IF required source fields or coverage are incomplete, THEN the pipeline shall block the affected monthly publication. | O§11.2; B§3; D§4 | BPP2-EXT-005 | extraction/source_closure | V-EXT-005 | BPP2-T04 | Coste, identidad, clínica, país, departamento, episodio o lote ausentes no publican ceros. |
| WHEN a source window contains no events, IF independently verified coverage is complete, THEN the pipeline shall emit zero activity for its expected clinics. | O§11.2; B§3; D§4 | BPP2-EXT-006 | extraction/source_closure | V-EXT-006 | BPP2-T04 | Vacío con cobertura produce cero; vacío sin control produce Incomplete. |
| The extractor shall enforce explicit regional read bounds without silently truncating a monthly dataset. | O§11.2; B§3; D§4 | BPP2-EXT-007 | extraction/source_closure | V-EXT-007 | BPP2-T04 | Actual materialización sin límite operativo; propuesta cap configurable y error al excederlo. |
| WHEN identical event identities are repeated, the pipeline shall retain one contribution per trusted source identity and canonical fact. | O§11.2; B§3; D§4 | BPP2-EXT-008 | extraction/source_closure | V-EXT-008 | BPP2-T04 | eventId/hash iguales y clave semántica iguales conservan KPI y hash. |
| IF one canonical identity has incompatible content, THEN the pipeline shall reject the partition pending an authorized revision. | O§11.2; B§3; D§4 | BPP2-EXT-009 | extraction/source_closure | V-EXT-009 | BPP2-T04 | Conflicto bloquea; no selección por recepción o PK. |
| The transformation shall calculate Supply Cost per Clinic as the exact sum of canonical inbound total_cost. | O§11.3; B§§2,4; D§3; R-R05 | BPP2-TRF-001 | metrics | V-TRF-001 | BPP2-T05 | Decimal: 10.25+20.50=30.75 USD; sin coste actual de catálogo ni float. |
| The transformation shall calculate Supply Consumption Volume as the count of canonical outbound consumption events. | O§11.3; B§§2,4; D§3; R-R05 | BPP2-TRF-002 | metrics | V-TRF-002 | BPP2-T05 | Dos eventos con cantidades 3 y 8 dan 2; departamentos reconciliados. |
| The transformation shall calculate Critical Stockout Frequency as the count of canonical threshold-crossing episodes. | O§11.3; B§§2,4; D§3; R-R05 | BPP2-TRF-003 | metrics | V-TRF-003 | BPP2-T05 | Reemisión de un episodio no incrementa; dos episodios distintos dan 2. |
| The transformation shall calculate Expiry Risk Count using the formula approved after reconciling the briefing and Part 1 design. | O§11.3; B§§2,4; D§3; R-R05 | BPP2-TRF-004 | metrics | V-TRF-004 | BPP2-T02 | R05: decidir count de flags vs lotes distintos antes de cambiar cálculo; ejemplos en reconciliación. |
| The transformation shall produce one row per clinic_id and UTC month_start. | O§11.3; B§§2,4; D§3; R-R05 | BPP2-TRF-005 | metrics | V-TRF-005 | BPP2-T01 | Grain clínica-mes, country atributo validado; sin fila por departamento. |
| The transformation shall preserve USD for US clinics and GBP for UK clinics without currency conversion. | O§11.3; B§§2,4; D§3; R-R05 | BPP2-TRF-006 | metrics | V-TRF-006 | BPP2-T05 | Golden US/UK y rechazo de moneda incompatible; ningún total combinado. |
| IF a required amount or dimension is null or invalid, THEN the transformation shall reject the affected partition. | O§11.3; B§§2,4; D§3; R-R05 | BPP2-TRF-007 | metrics | V-TRF-007 | BPP2-T05 | NULL/NaN/negativo/moneda inválida/overflow no se convierten en cero ni se omiten. |
| WHEN source events arrive out of order, the transformation shall aggregate by event time rather than receipt time. | O§11.3; B§§2,4; D§3; R-R05 | BPP2-TRF-008 | metrics | V-TRF-008 | BPP2-T05 | Permutaciones y recepción marzo/hecho enero producen el mes y hash iguales. |
| The transformation shall keep v1 KPIs free of ratio calculations. | O§11.3; B§§2,4; D§3; R-R05 | BPP2-TRF-009 | metrics | V-TRF-009 | BPP2-T01 | Ninguno de los cuatro KPI usa denominador; caso denominador cero no aplicable a v1. |
| The loader shall target reporting.monthly_clinic_supply_performance with the ten briefing columns and their approved types. | O§11.4; B§5; D§6 | BPP2-LOD-001 | publication/models | V-LOD-001 | BPP2-T01 | Inspección de modelo y 0024; verificación SQL pendiente en V-LOD-005. |
| The loader shall replace KPI values on conflict with the unique clinic_id and month_start key. | O§11.4; B§5; D§6 | BPP2-LOD-002 | publication/models | V-LOD-002 | BPP2-T06 | Upsert no suma incrementos; UUID destino conservado en replay. |
| WHEN a regional publication commits, the loader shall commit business rows, lineage and publication marker atomically. | O§11.4; B§5; D§6 | BPP2-LOD-003 | publication/models | V-LOD-003 | BPP2-T06 | Lectura no ve staging parcial; marker y generación corresponden a hash completo. |
| IF loading fails before commit, THEN the loader shall preserve the previous valid publication. | O§11.4; B§5; D§6 | BPP2-LOD-004 | publication/models | V-LOD-004 | BPP2-T06 | Fallo inyectado y rollback; cero filas parcialmente visibles. |
| The active destination shall retain the briefing schema after applying existing migrations in an isolated database. | O§11.4; B§5; D§6 | BPP2-LOD-005 | publication/models | V-LOD-005 | BPP2-T06 | SQL information_schema: 10 columnas, tipos, defaults, NOT NULL y UNIQUE exactos; linaje auxiliar. |
| The flow shall include at least one explicitly non-critical evaluation task. | O§12; D§§9,11 | BPP2-RES-001 | orchestration/retry | V-RES-001 | BPP2-T07 | Propuesta evaluation_snapshot_task, sin replicar board_pack de Parte 3. |
| WHEN the optional task is invoked, the flow shall request its Prefect state using return_state=True. | O§12; D§§9,11 | BPP2-RES-002 | orchestration/retry | V-RES-002 | BPP2-T07 | Prueba observa invocación de task, no sólo subflow existente. |
| WHEN the optional task returns a state, the flow shall inspect that state explicitly. | O§12; D§§9,11 | BPP2-RES-003 | orchestration/retry | V-RES-003 | BPP2-T07 | is_completed y fallo terminal diferenciados; sin excepción propagada al camino crítico. |
| IF optional evaluation fails, THEN the flow shall preserve committed business results. | O§12; D§§9,11 | BPP2-RES-004 | orchestration/retry | V-RES-004 | BPP2-T07 | Inyección de error de snapshot deja marker y KPI intactos; flow principal Completed. |
| IF optional evaluation fails, THEN the system shall durably record its sanitized diagnostic. | O§12; D§§9,11 | BPP2-RES-005 | orchestration/retry | V-RES-005 | BPP2-T10 | Registro de evaluación asociado a ejecución; sin nuevo enum público. |
| Every external-I/O task shall have an explicit bounded retry policy for transient failures. | O§12; D§§9,11 | BPP2-RES-006 | orchestration/retry | V-RES-006 | BPP2-T07 | Existentes retries=2 delays=[1,5], pero clasificador actual reintenta Exception genérico. |
| IF an external operation fails permanently, THEN the task shall not retry that permanent failure indiscriminately. | O§12; D§§9,11 | BPP2-RES-007 | orchestration/retry | V-RES-007 | BPP2-T07 | Config inválida/contrato incompatible fallan al primer intento; actual RuntimeError genérico puede reintentarse. |
| IF a critical task exhausts recoverable attempts, THEN the flow shall terminate without publishing invalid results. | O§12; D§§9,11 | BPP2-RES-008 | orchestration/retry | V-RES-008 | BPP2-T07 | 3 intentos máximos por ejecución Prefect; metadata fallo y marker ausente. |
| WHEN a commit acknowledgement is ambiguous, the system shall verify its durable publication before reporting success or retrying. | O§12; D§§9,11 | BPP2-RES-009 | orchestration/retry | V-RES-009 | BPP2-T07 | Corte tras commit recupera marker/hash/generación sin duplicación. |
| A costly transformation task shall define cache_key_fn. | O§13; R-R03 | BPP2-CCH-001 | orchestration/pure_compute | V-CCH-001 | BPP2-T08 | Actual NO_CACHE; propuesta calculate_metrics_task aislada de escrituras/checkpoints. |
| The cached transformation shall define cache_expiration of one hour. | O§13; R-R03 | BPP2-CCH-002 | orchestration/pure_compute | V-CCH-002 | BPP2-T08 | timedelta(hours=1); reloj controlado: hit antes, miss tras expiración. |
| The cache identity shall include source scope, window, canonical input content, coverage and formula versions. | O§13; R-R03 | BPP2-CCH-003 | orchestration/pure_compute | V-CCH-003 | BPP2-T08 | Clave descrita en PLAN; igualdad bajo reordenación, cambio de cualquier componente invalida. |
| WHILE a validated cache entry matches the current full input identity and has not expired, the transformation shall reuse its result. | O§13; R-R03 | BPP2-CCH-004 | orchestration/pure_compute | V-CCH-004 | BPP2-T08 | Segunda corrida con UUID diferente reutiliza output; contador de cálculo no incrementa. |
| WHEN source content or calculation parameters change, the transformation shall invalidate the prior cached result. | O§13; R-R03 | BPP2-CCH-005 | orchestration/pure_compute | V-CCH-005 | BPP2-T08 | Evento tardío/coste/control/versión/país/entorno generan miss antes de una hora. |
| The cache shall persist validated aggregate results for reuse across separate local executions. | O§13; R-R03 | BPP2-CCH-006 | orchestration/pure_compute | V-CCH-006 | BPP2-T08 | Actual persist_result=False y PREFECT_HOME temporal; propuesta directorio regional estable aprobado. |
| The system shall execute load, validation and execution metadata even when the transformation cache is hit. | O§13; R-R03 | BPP2-CCH-007 | orchestration/pure_compute | V-CCH-007 | BPP2-T08 | Nuevo run genera checkpoints/metadata/marker; ninguna task esencial cacheada. |
| IF a persisted cache result fails integrity validation, THEN the system shall recalculate it from the verified snapshot. | O§13; R-R03 | BPP2-CCH-008 | orchestration/pure_compute | V-CCH-008 | BPP2-T08 | Resultado corrupto/ausente produce miss seguro, nunca publicación de hash incorrecto. |
| WHEN the same source dataset is processed repeatedly, the business KPI state shall remain equivalent. | O§14; B§5; D§§7,10 | BPP2-IDM-001 | publication/jobs | V-IDM-001 | BPP2-T09 | Comparar todas columnas de negocio; UUID conservado, computed_at y metadata fuera de equivalencia. |
| The pipeline shall record independent execution metadata without duplicating natural business keys. | O§14; B§5; D§§7,10 | BPP2-IDM-002 | publication/jobs | V-IDM-002 | BPP2-T09 | Dos solicitudes autorizadas diferentes: dos evidencias de ejecución, una fila por clínica-mes. |
| WHILE runs overlap on a source-country-month window, PostgreSQL shall enforce exclusive ownership with fencing. | O§14; B§5; D§§7,10 | BPP2-IDM-003 | publication/jobs | V-IDM-003 | BPP2-T09 | CLI/API simultáneos y locks vigentes: un propietario; token vencido rechazado. |
| WHEN a newer source snapshot supersedes an older snapshot, the loader shall reject obsolete publication attempts. | O§14; B§5; D§§7,10 | BPP2-IDM-004 | publication/jobs | V-IDM-004 | BPP2-T09 | Fresh-source check y fencing impiden overwrite viejo aunque caché válida. |
| WHEN late events affect a reopened month, the pipeline shall recompute that month under the existing approved reopening policy. | O§14; B§5; D§§7,10 | BPP2-IDM-005 | publication/jobs | V-IDM-005 | BPP2-T09 | Dos meses cerrados; fuera de ventana backfill explícito; sin escribir fuente. |
| WHEN a canonical revision changes clinic-month membership, the pipeline shall reconcile both previous and new partitions. | O§14; B§5; D§§7,10 | BPP2-IDM-006 | publication/jobs | V-IDM-006 | BPP2-T09 | Revisión explícita por hash; autorización sintética existente; no país/moneda ni anulación. |
| IF a manual idempotency key is reused with different parameters, THEN the API shall return HTTP 409. | O§14; B§5; D§§7,10 | BPP2-IDM-007 | publication/jobs | V-IDM-007 | BPP2-T09 | Misma clave/mismo ámbito/parámetros recupera run; parámetros distintos no ejecutan. |
| WHEN an execution starts, the system shall durably record its start time. | O§15; D§8 | BPP2-MET-001 | observability/models | V-MET-001 | BPP2-T10 | Registro antes de extracción; request y Prefect execution correlacionados. |
| WHEN an execution terminates normally or with a handled failure, the system shall durably record its finish time. | O§15; D§8 | BPP2-MET-002 | observability/models | V-MET-002 | BPP2-T10 | Hora UTC >= inicio para Completed/Failed/Incomplete/Cancelled interno. |
| Execution metadata shall report records_processed as the number of verified canonical input records staged. | O§15; D§8 | BPP2-MET-003 | observability/models | V-MET-003 | BPP2-T10 | No confundir eventos físicos, filas de KPI, intentos o cache hits; 0 antes de snapshot confirmado. |
| WHEN an execution reaches a terminal outcome, the system shall persist its final status. | O§15; D§8 | BPP2-MET-004 | observability/models | V-MET-004 | BPP2-T10 | Completed requiere marker; crash conserva Running hasta recuperación; no éxito inventado. |
| WHEN an execution captures an error, the system shall persist a sanitized error code. | O§15; D§8 | BPP2-MET-005 | observability/models | V-MET-005 | BPP2-T10 | Error crítico existente; task opcional necesita auxiliar y migración propuesta autorizada. |
| Failure metadata shall survive rollback of the business publication transaction. | O§15; D§8 | BPP2-MET-006 | observability/models | V-MET-006 | BPP2-T10 | Transacción separada de registro de fallo; caída total DB deja evidencia pendiente explícita. |
| Execution metadata shall correlate the business run with the real Prefect flow run ID. | O§15; D§8 | BPP2-MET-007 | observability/models | V-MET-007 | BPP2-T10 | pipeline_executions/0025; dos ejecuciones mantienen correlaciones independientes. |
| WHERE optional evaluation is enabled, the metadata shall distinguish successful business publication from failed secondary evaluation. | O§15; D§8 | BPP2-MET-008 | observability/models | V-MET-008 | BPP2-T10 | Auxiliar propuesta status/errors/cache_hit/origin; API mantiene status Completed y contrato cerrado. |
| WHEN python data/pipelines/pipeline.py is executed from the configured monorepo root, the entry point shall invoke the existing principal flow through the durable dispatcher. | O§16; R-R02 | BPP2-CLI-001 | pipeline.py/cli | V-CLI-001 | BPP2-T11 | Proceso real desde raíz; no ETL duplicado ni nuevo scheduler obligatorio. |
| WHEN the configured uv command is used from the root, it shall resolve the same installed Python package. | O§16; R-R02 | BPP2-CLI-002 | pipeline.py/cli | V-CLI-002 | BPP2-T11 | uv run --project services/central-api --frozen python data/pipelines/pipeline.py. |
| WHEN the CLI is invoked without arguments, it shall select the previous closed UTC calendar month in the authorized regional configuration. | O§16; R-R02 | BPP2-CLI-003 | pipeline.py/cli | V-CLI-003 | BPP2-T11 | País desde configuración explícita aprobada; sin región -> salida2 antes de DB; calendario no soportado -> salida2. |
| IF CLI parameters or required local configuration are invalid, THEN the CLI shall exit with code 2 before dispatch. | O§16; R-R02 | BPP2-CLI-004 | pipeline.py/cli | V-CLI-004 | BPP2-T11 | Mes YYYY-MM-01, país US/UK, entorno development/test y DB loopback; sin cargar secretos automáticamente. |
| WHEN the CLI run finishes, it shall exit with code 0 for valid business publication and code 1 for critical failure. | O§16; R-R02 | BPP2-CLI-005 | pipeline.py/cli | V-CLI-005 | BPP2-T11 | Optional fallida conserva0; crash/Incomplete/Failed no devuelve éxito; stdout resumen sanitizado. |
| The pipeline documentation shall describe the exact root CLI commands, prerequisites and monthly reporting cycle. | O§16; R-R02 | BPP2-CLI-006 | pipeline.py/cli | V-CLI-006 | BPP2-T11 | Ampliación controlada futura del diseño y README bilingües; calendario2027 explícito. |
| WHEN an authorized client requests GET /reporting/pipeline-runs/latest, the API shall return the latest visible durable run metadata. | O§17; B§6; D§12 | BPP2-API-001 | router/requests/schemas | V-API-001 | BPP2-T12 | RunStatus actual; 404 sin corrida; alcance country validado. |
| WHEN an authorized client posts /reporting/pipeline-runs, the API shall persist a request and return HTTP 202 without waiting for ETL. | O§17; B§6; D§12 | BPP2-API-002 | router/requests/schemas | V-API-002 | BPP2-T12 | Idempotency-Key, body existente, Location y status_url; worker durable reiniciable. |
| WHEN an authorized client queries monthly-clinic-supply-performance, the API shall read published KPIs without recalculating them. | O§17; B§6; D§12 | BPP2-API-003 | router/requests/schemas | V-API-003 | BPP2-T12 | Respuesta exacta briefing; fecha opcional, default último mes completo US/UK. |
| The reporting responses shall retain their existing closed schemas and exact numeric serialization. | O§17; B§6; D§12 | BPP2-API-004 | router/requests/schemas | V-API-004 | BPP2-T01 | Decimal JSON number; sin campo warning agregado unilateralmente ni cambio de tipos Parte3. |
| IF reporting parameters are invalid, THEN the API shall return the existing sanitized validation response. | O§17; B§6; D§12 | BPP2-API-005 | router/requests/schemas | V-API-005 | BPP2-T12 | 422 fechas/unknown fields, 413 body>4096; 503 persistencia indisponible; 409 solapamiento. |
| The manual execution lifecycle shall remain durable across an API process restart. | O§17; B§6; D§12 | BPP2-API-006 | router/requests/schemas | V-API-006 | BPP2-T12 | Pending almacenado en PostgreSQL; dispatcher recupera; no BackgroundTasks efímero sustituto. |
| The reporting runtime shall keep long synchronous work off the FastAPI event loop. | O§17; B§6; D§12 | BPP2-API-007 | router/requests/schemas | V-API-007 | BPP2-T12 | POST sólo persiste; executor existente fuera de loop; prueba petición concurrente. |
| Reporting shall enforce existing signed Bearer authentication and scoped reporting authorization. | O§§8,18; A; C; B§7 | BPP2-SEC-001 | policies/privacy/runtime | V-SEC-001 | BPP2-T13 | 401/403; roles read direction/compliance, status también technology/admin, run technology/admin, backfill admin. |
| The pipeline shall exclude real or simulated patient information from source projections, outputs, cache, evaluation artifacts and logs. | O§§8,18; A; C; B§7 | BPP2-SEC-002 | policies/privacy/runtime | V-SEC-002 | BPP2-T13 | Allowlist suministros, no joins a pacientes, errores sin payload/credenciales. |
| The pipeline shall preserve regional source boundaries without cross-country fallback. | O§§8,18; A; C; B§7 | BPP2-SEC-003 | policies/privacy/runtime | V-SEC-003 | BPP2-T13 | País/entorno/source_instance en todos los controles y clave caché; ningún traslado sanitario. |
| The SDD shall leave protected project files and operations unchanged. | O§§8,18; A; C; B§7 | BPP2-SEC-004 | policies/privacy/runtime | V-SEC-004 | BPP2-T01 | Sin cambio a Memory Bank/Rules/CONTEXT/briefing/env/CI/infra/auth/migraciones existentes; sin commit/push. |
| WHEN a future change affects retention, audit, PHI or international access, the change shall require Claire Whitfield's Compliance and Data Governance review. | O§§8,18; A; C; B§7 | BPP2-SEC-005 | policies/privacy/runtime | V-SEC-005 | BPP2-T13 | Revisión real pendiente para uso real; perfil académico sintético no es aprobación clínica. |
| GET /telemetry/report shall preserve its existing technical contract and behavior. | O§§8,20,25; usuario adicional | BPP2-REG-001 | tests/telemetry/part3 | V-REG-001 | BPP2-T14 | period+3series; regresión real enfocada; TTL60 permanece. |
| The increment shall leave telemetry analysis, event contracts and capture frontend unchanged. | O§§8,20,25; usuario adicional | BPP2-REG-002 | tests/telemetry/part3 | V-REG-002 | BPP2-T01 | Hashes y diff protegidos contra HEAD; ninguna remediación de fuente incluida. |
| Part 3 subflows shall retain their input/output and publication semantics. | O§§8,20,25; usuario adicional | BPP2-REG-003 | tests/telemetry/part3 | V-REG-003 | BPP2-T14 | test_business_subflows; UUID-only y marker exigido; fallo/cancelación/replay. |
| Part 3 board-pack rendering shall retain its existing monthly report compatibility. | O§§8,20,25; usuario adicional | BPP2-REG-004 | tests/telemetry/part3 | V-REG-004 | BPP2-T14 | test_business_board_pack; Markdown US/USD y UK/GBP, cuatro KPI, sin UI nueva. |
| Validation shall use reproducible isolated PostgreSQL and synthetic supply data. | O§§18–23,26–27; A | BPP2-TST-001 | validation/SDD | V-TST-001 | BPP2-T15 | No .env compartido, DB nueva QA; ningún dato/volumen existente alterado. |
| Validation shall cover every EARS requirement with an independently inspectable verification result. | O§§18–23,26–27; A | BPP2-TST-002 | validation/SDD | V-TST-002 | BPP2-T15 | RTM V-XXX-NNN y resultado ejecutado; histórico no equivale a prueba nueva. |
| Validation shall exercise cross-process cache reuse and invalidation within the one-hour TTL. | O§§18–23,26–27; A | BPP2-TST-003 | validation/SDD | V-TST-003 | BPP2-T15 | Dos procesos con mismo backend Prefect y directorio regional estable; no mock como prueba única. |
| Validation shall execute the root CLI and verify SQL and HTTP results against an independent golden dataset. | O§§18–23,26–27; A | BPP2-TST-004 | validation/SDD | V-TST-004 | BPP2-T15 | Costo30.75USD/7.50GBP; consumo2; episodio1; caducidad tras D2-05. |
| The audit shall classify every official clause and checklist item against implementation evidence. | O§§18–23,26–27; A | BPP2-TST-005 | validation/SDD | V-TST-005 | BPP2-T01 | Tabla oficial y RTM; categorías solicitadas y brechas enlazadas. |
| The audit shall preserve historical SDD artifacts and an integral copy of the official statement. | O§§18–23,26–27; A | BPP2-TST-006 | validation/SDD | V-TST-006 | BPP2-T01 | Expediente nuevo; SHA256 source==copy; históricos sin modificación. |

# # Disposición de casos no aplicables

Denominador cero: no ratio en los cuatro KPI, V-TRF-009 prueba alcance; no inventar fórmula. Scheduler/deployment/Cloud/Supabase: no requisitos obligatorios de esta revisión, runtime existente se reutiliza. Dashboard visual nuevo: fuera de alcance; Parte3 existente es board pack Markdown y subflows, V-REG-003/004. Pruebas de infraestructura/despliegue/PHIreal: no ejecutadas ni autorizadas. R05 no es N/A: queda BLOCKED hasta decisión. La ratificación de estas disposiciones corresponde a la revisión del SDD/evaluador cuando afecten equivalencia académica.


## Revisión posterior vigente —2026-12-30

Este contenido conserva el baseline/historia. La ratificación y autorización posterior cierran G1/G2; ver [conformidad vigente](current-compliance.md), [autorización](authorization-2026-12-30.md) y [revisión del incremento autorizado](resilience-delivery-review.md). Los estados anteriores no describen el runtime actual. Se mantiene la limitación de calendario2027 y el alcance exclusivamente sintético.
