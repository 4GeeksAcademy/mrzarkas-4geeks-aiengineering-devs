# SPEC — Business Performance Pipeline · Parte 3

Fecha: 2026-12-30. Estado recomendado: **READY WITH CONDITIONS**, exclusivamente para planificar el prototipo sintético. Revisión documental no equivale a implementación, producción ni aprobación de stakeholders.

## Contexto, objetivo y alcance

Completar la Parte 3 sobre `main@48e2fa8`: conservar los tres subflows existentes y su resiliencia, explicitar el paso de resultados, aislar cuatro cálculos en tasks testeables y añadir una vista mensual en el backoffice actual. Esta ejecución genera sólo SDD. Las nuevas obligaciones son las de U; los contratos heredados B/D/H2 se preservan. El alcance futuro requiere autorización posterior antes de implementar.

Fuera de alcance: modificar telemetría técnica o fuentes, pacientes, nuevas fórmulas/KPI, FX, auth/retención, infraestructura/CI, dependencias, migraciones existentes, reorganización de aplicaciones y operación real. `memory-bank/**`, `.agents/rules/**` y briefing original permanecen intactos.

## Fuentes y precedencia

- **U**: solicitud adjunta «HealthCore — Business Performance Pipeline Production Readiness», §§1–25; fuente primaria de esta Parte 3. No hay un enunciado separado de pipeline Parte 3 en docs/telemetry: ejercicio01–04 pertenecen al hito de telemetría.
- **B**: `healthcore-BRIEFING.md` (fuente local aportada por el propietario, no publicada), ruta real y casing del briefing solicitado como HEALTHCORE-BRIEFING.md. SHA256 `81a5a688dd280ee11a975e7862d6d533ab8f8b9a58ead4ffaee404e358b945da`.
- **A/C**: AGENTS.md, CONTEXT.md, Memory Bank obligatorio, convenciones y Rules leídas. C para negocio; código/configuración para estado técnico; Memory Bank como contexto histórico. Sus rutas obsoletas no se corrigen silenciosamente.
- **D**: [PIPELINE_DESIGN.md](../../../data/pipelines/PIPELINE_DESIGN.md), D01–D09 y §§1–16, con incrementos posteriores fechados.
- **H1**: [Parte 1](../business-performance-pipeline/spec.md), plan/tasks, revisiones y diseño original `1e419e4`. Enunciado original de Parte 1 no localizado como archivo independiente: no reconstruir sus preguntas literalmente.
- **H2**: [Parte 2](../business-performance-pipeline-part-02/spec.md), plan/tasks, official-statement.md, autorización de caducidad y cierre UTC, closure-delivery-review.md y XML histórico.
- **E**: código del checkout y [discovery](reconciliation-report.md), con pruebas de lectura estática. La RTM usa V-* para validaciones previstas, no resultados ejecutados.

## Baseline y contratos

Tres hijos `extract_subflow/transform_subflow/load_subflow`, tasks ETL, `calculate_metrics_task`, evaluación opcional, cache TTL1h y CLI ya existen. Hay pruebas de métricas y subflows bajo `services/central-api/tests`; no hay suite raíz ni página reporting. Reporting real vive en `services/central-api/app/reporting/`, equivalente al módulo lógico services/reporting. Backoffice Next.js16/React19/TypeScript, basePath `/next`.

Destino mensual: diez columnas exactas de B§5, UNIQUE(clinic_id,month_start), linaje aparte. GET mensual `{month_start, clinics:[{clinic_id,country,total_supply_cost,supply_consumption_count,critical_stockout_count,expiry_risk_count,currency}]}`. Sólo query month_start; default último mes completo de ambos países. Sin department ni computed_at públicos. GET latest, POST durable202 y polling permanecen sin cambios. Lectura mensual sólo direction/compliance con scopes US+UK. Ausencia404, incompleto/DB503, auth401/403, validación422; `private,no-store`, `Vary: Authorization`. Coste JSON number exacto; el UI sólo formatea.

## Requisitos normativos EARS

Prioridades P0 obligatorios críticos, P1 obligatorios de mantenibilidad/presentación, P2 opcional. La categoría es el patrón EARS. Dependencia general: autorización futura de implementación; para cada requisito, su tarea y las dependencias de esa tarea en tasks.md. El ID de validación de cada fila se enlaza a evidencia y gate en traceability-matrix.md. Ningún requisito funcional nuevo se marca cumplido en esta sesión.

### BPP-BASE-001 — Reconciliación verificable

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§§3–5; A.
- EARS: **The SDD shall reconcile Parts 1 and 2 against the checked-out implementation and dated evidence.**
- Justificación: Evitar reconstrucción de capacidades existentes.
- Criterios de aceptación: Inventario y matriz distinguen código observado, ejecución histórica y validación pendiente.
- Dependencias: F00-01 y sus prerrequisitos; GATE-00; aprobación futura del alcance.
- Método de validación: V-BASE-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-BASE-002 — Baseline Git

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§4; A.
- EARS: **The SDD shall identify the Git baseline, local changes and integration dependency before planning implementation.**
- Justificación: Preservar trabajo previo.
- Criterios de aceptación: main=48e2fa8; PR9/10/11 integradas; briefing no rastreado intacto; remoto vivo no verificado.
- Dependencias: F00-01 y sus prerrequisitos; GATE-00; aprobación futura del alcance.
- Método de validación: V-BASE-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-BASE-003 — Catálogo exacto

- Categoría: Ubiquitous. Prioridad: P0. Fuente: B§§2–4; U§5.2.
- EARS: **The system shall retain the four briefing KPIs with their ratified definitions, dimensions and units.**
- Justificación: Preservar significado de negocio.
- Criterios de aceptación: Cuatro filas en catálogo/cobertura; sin KPIs ejecutivos generales, ratios ni FX.
- Dependencias: F00-02 y sus prerrequisitos; GATE-00; aprobación futura del alcance.
- Método de validación: V-BASE-003, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-ARCH-001 — Evolución del paquete existente

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§§6–8; D§5.
- EARS: **The system shall evolve the existing data/pipelines business performance package and central reporting module.**
- Justificación: Evitar otro ETL o API.
- Criterios de aceptación: Una implementación en healthcore_business_performance y HTTP en app/reporting; Next.js existente.
- Dependencias: F01-01 y sus prerrequisitos; GATE-01; aprobación futura del alcance.
- Método de validación: V-ARCH-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-ARCH-002 — Contratos explícitos

- Categoría: Ubiquitous. Prioridad: P1. Fuente: U§§8,15.2.
- EARS: **The ETL subflows shall expose documented typed inputs and outputs and independently executable contracts.**
- Justificación: Permitir reuso sin RAM compartida.
- Criterios de aceptación: UUID, int, str y error/state documentados; ejecución independiente con request/checkpoint previo.
- Dependencias: F01-01 y sus prerrequisitos; GATE-01; aprobación futura del alcance.
- Método de validación: V-ARCH-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-FLOW-001 — Tres subflows reales

- Categoría: Event-driven. Prioridad: P0. Fuente: U§§8,19.
- EARS: **When a new monthly run is executed, the main flow shall invoke extraction, transformation and loading subflows decorated with @flow in that order.**
- Justificación: Jerarquía observable.
- Criterios de aceptación: Tres hijos reales en Prefect; no reemplazar los existentes; replay ya publicado puede cortocircuitar.
- Dependencias: F02-04 y sus prerrequisitos; GATE-02; aprobación futura del alcance.
- Método de validación: V-FLOW-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-FLOW-002 — Coordinador y paso de resultados

- Categoría: Event-driven. Prioridad: P0. Fuente: U§8.
- EARS: **When an extraction completes, the coordinator shall pass its validated count to transformation and pass the transformation run reference to loading.**
- Justificación: Hacer explícita la dependencia de fases.
- Criterios de aceptación: expected_records_processed opcional; str UUID de transformación convertido y validado para carga; sin fórmulas en padre.
- Dependencias: F02-04 y sus prerrequisitos; GATE-02; aprobación futura del alcance.
- Método de validación: V-FLOW-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-FLOW-003 — Sin estado global de datos

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§8.
- EARS: **The subflows shall exchange execution data through explicit parameters and verified durable checkpoints without mutable global data.**
- Justificación: Evitar cruces entre corridas.
- Criterios de aceptación: No nuevas globals/datasets/factories globales; ContextVar existente sólo contexto acotado con reset.
- Dependencias: F02-04 y sus prerrequisitos; GATE-02; aprobación futura del alcance.
- Método de validación: V-FLOW-003, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-FLOW-004 — Errores críticos

- Categoría: Unwanted behavior. Prioridad: P0. Fuente: U§§8,10.
- EARS: **If a critical ETL subflow fails, then the main flow shall propagate failure or Incomplete and shall not report a successful publication.**
- Justificación: No éxito aparente.
- Criterios de aceptación: Estados hijo inspeccionados; carga falsa Completed sin marker falla; no nuevos estados públicos.
- Dependencias: F02-04 y sus prerrequisitos; GATE-02; aprobación futura del alcance.
- Método de validación: V-FLOW-004, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-FLOW-005 — Vocabulario de dominio

- Categoría: Ubiquitous. Prioridad: P1. Fuente: U§8.5.
- EARS: **The new KPI tasks and tests shall use HealthCore clinic supply vocabulary while preserving existing callable interfaces.**
- Justificación: Compatibilidad y legibilidad.
- Criterios de aceptación: Nombres supply_cost_per_clinic, supply_consumption_volume, critical_stockout_frequency, expiry_risk_count; nombres existentes conservados por reconciliación.
- Dependencias: F01-01 y sus prerrequisitos; GATE-01; aprobación futura del alcance.
- Método de validación: V-FLOW-005, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-EXT-001 — Fuentes y ventana

- Categoría: Event-driven. Prioridad: P0. Fuente: B§3; U§8.1; D§4.
- EARS: **When extracting monthly supply facts, the system shall retain the four canonical event types, UTC half-open window and existing country and clinic filters.**
- Justificación: No ampliar origen.
- Criterios de aceptación: Inicio incluido/fin excluido; lecturas de dominio sólo controles existentes; límites sin truncamiento.
- Dependencias: F02-01 y sus prerrequisitos; GATE-02; aprobación futura del alcance.
- Método de validación: V-EXT-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-EXT-002 — Deduplicación y cobertura

- Categoría: Unwanted behavior. Prioridad: P0. Fuente: D§§7–8; U§8.1.
- EARS: **If source identity, quality or coverage cannot be reconciled, then extraction shall prevent publication of that partition.**
- Justificación: Ausencia no equivale a cero.
- Criterios de aceptación: Copias idénticas dedup; hash conflictivo, histórico NULL y gap mantienen publicación previa.
- Dependencias: F02-01 y sus prerrequisitos; GATE-02; aprobación futura del alcance.
- Método de validación: V-EXT-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TRF-001 — Cálculo puro y único

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§§8.2,9,13.
- EARS: **The KPI transformations shall share one pure implementation of each formula without PostgreSQL or external service access.**
- Justificación: Evitar fórmulas divergentes.
- Criterios de aceptación: Helpers usados tanto por cálculo directo como wrappers .fn; cuatro wrappers reales, no tres pruebas del mismo cálculo.
- Dependencias: F02-02 y sus prerrequisitos; GATE-02; aprobación futura del alcance.
- Método de validación: V-TRF-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TRF-002 — Coste exacto

- Categoría: Ubiquitous. Prioridad: P0. Fuente: B§§2–4; D§3.
- EARS: **The Supply Cost per Clinic transformation shall sum exact total_cost values of canonical monthly inbound purchase facts.**
- Justificación: Dinero exacto.
- Criterios de aceptación: 10.25+20.50=30.75 USD; UK 7.50 GBP separado; coste NULL/NaN/float inválido nunca cero.
- Dependencias: F03-02 y sus prerrequisitos; GATE-03; aprobación futura del alcance.
- Método de validación: V-TRF-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TRF-003 — Volumen de consumo

- Categoría: Ubiquitous. Prioridad: P0. Fuente: B§§2–4; D§3.
- EARS: **The Supply Consumption Volume transformation shall count canonical outbound consumption facts and reconcile counts by department.**
- Justificación: Eventos y unidades distintos.
- Criterios de aceptación: Dos eventos con cantidades 9 y 1 producen 2, no 10; departamentos 1+1=2.
- Dependencias: F03-03 y sus prerrequisitos; GATE-03; aprobación futura del alcance.
- Método de validación: V-TRF-003, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TRF-004 — Frecuencia crítica

- Categoría: Ubiquitous. Prioridad: P0. Fuente: B§2; D D02.
- EARS: **The Critical Stockout Frequency transformation shall count distinct canonical threshold-crossing episodes per clinic and month.**
- Justificación: No contar sondeos repetidos.
- Criterios de aceptación: Mismo episode_id no duplica; dos episodios válidos producen 2; episode_id ausente rechaza.
- Dependencias: F03-04 y sus prerrequisitos; GATE-03; aprobación futura del alcance.
- Método de validación: V-TRF-004, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TRF-005 — Lotes en riesgo

- Categoría: Ubiquitous. Prioridad: P0. Fuente: B§§2,4; D D03; H2 autorización.
- EARS: **The Expiry Risk Count transformation shall count distinct flagged lot_id values per clinic and month under the ratified canonical-flag policy.**
- Justificación: Conservar ratificación posterior.
- Criterios de aceptación: Lote repetido canónico=1; dos lotes=2; conflicto lote/producto rechaza; no cambiar briefing.
- Dependencias: F03-05 y sus prerrequisitos; GATE-03; aprobación futura del alcance.
- Método de validación: V-TRF-005, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TRF-006 — Defensa de entradas

- Categoría: Unwanted behavior. Prioridad: P0. Fuente: U§9.3; D§13.
- EARS: **If a KPI input is malformed or incomplete, then the transformation shall reject it with a safe error rather than silently substitute zero.**
- Justificación: Evitar indicadores falsos.
- Criterios de aceptación: Casos campos/tipos/nulos/fechas/hash/country; vacío cero sólo cobertura positiva; no denominadores en v1.
- Dependencias: F03-06 y sus prerrequisitos; GATE-03; aprobación futura del alcance.
- Método de validación: V-TRF-006, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-LOAD-001 — PostgreSQL y grain

- Categoría: Ubiquitous. Prioridad: P0. Fuente: B§5; U§§6.1,8.3.
- EARS: **The loading subflow shall retain PostgreSQL and reporting.monthly_clinic_supply_performance with its existing ten-column clinic-month contract.**
- Justificación: Persistencia autorizada equivalente a Supabase.
- Criterios de aceptación: Tipos/defaults/UNIQUE(clinic_id,month_start) iguales; ninguna migración nueva prevista.
- Dependencias: F02-03 y sus prerrequisitos; GATE-04; aprobación futura del alcance.
- Método de validación: V-LOAD-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-LOAD-002 — Atomicidad e idempotencia

- Categoría: Event-driven. Prioridad: P0. Fuente: B§5; D§7; U§8.3.
- EARS: **When loading or replaying a monthly partition, the system shall publish all validated rows atomically without duplicate clinic-month keys.**
- Justificación: Recuperación consistente.
- Criterios de aceptación: Rollback intacto, replay estable, 1412/847 en staging de entrada, fence y ACK ambiguo preservados.
- Dependencias: F04-02 y sus prerrequisitos; GATE-04; aprobación futura del alcance.
- Método de validación: V-LOAD-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-LOAD-003 — Marker como prueba

- Categoría: Unwanted behavior. Prioridad: P0. Fuente: D§10; U§10.
- EARS: **If no verified PostgreSQL publication marker exists, then neither the main flow nor the CLI shall report Completed.**
- Justificación: No confiar sólo en Prefect.
- Criterios de aceptación: SQL marker/hash/rows y estado durable concuerdan; falso Completed provoca código 1.
- Dependencias: F04-01 y sus prerrequisitos; GATE-04; aprobación futura del alcance.
- Método de validación: V-LOAD-003, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TEST-001 — Archivo y tasks distintas

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§9.
- EARS: **The tests/pipelines/test_pipeline.py unit suite shall test at least three distinct decorated business KPI transformation tasks.**
- Justificación: Exigencia literal no cubierta por ruta histórica.
- Criterios de aceptación: Cuatro tasks probadas vía .fn, no sólo calculate_metrics ni mocks de la fórmula.
- Dependencias: F03-01 y sus prerrequisitos; GATE-03; aprobación futura del alcance.
- Método de validación: V-TEST-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TEST-002 — Aislamiento unitario

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§9.1.
- EARS: **The transformation unit tests shall use deterministic synthetic in-memory fixtures without PostgreSQL, APIs, credentials, containers or a Prefect server.**
- Justificación: Pruebas reproducibles.
- Criterios de aceptación: IDs/fechas fijos; bloqueadores de IO; no importar fixtures de integración; ninguna lectura .env.
- Dependencias: F03-01 y sus prerrequisitos; GATE-03; aprobación futura del alcance.
- Método de validación: V-TEST-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TEST-003 — Comando literal

- Categoría: Event-driven. Prioridad: P0. Fuente: U§9.4.
- EARS: **When python -m pytest tests/pipelines/test_pipeline.py is invoked from the monorepo root in the existing configured Python environment, the unit suite shall pass.**
- Justificación: Compatibilidad de ruta raíz.
- Criterios de aceptación: Comando exacto exit0; ruta de imports local resuelta en conftest acotado; sin pyproject/lock nuevos.
- Dependencias: F03-07 y sus prerrequisitos; GATE-03; aprobación futura del alcance.
- Método de validación: V-TEST-003, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-TEST-004 — Oráculo matemático

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§9.2.
- EARS: **Each KPI unit test shall document its input, independent expected result and mathematical justification.**
- Justificación: No espejo del código.
- Criterios de aceptación: Coste/consumo/episodios/lotes con constantes calculadas manualmente y requisito en docstring.
- Dependencias: F03-07 y sus prerrequisitos; GATE-03; aprobación futura del alcance.
- Método de validación: V-TEST-004, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-CLI-001 — Entrada preservada

- Categoría: Event-driven. Prioridad: P0. Fuente: U§10; H2.
- EARS: **When python data/pipelines/pipeline.py is invoked from the root, the installed CLI shall execute the complete ETL using existing configuration and arguments.**
- Justificación: No reconstruir entrypoint correcto.
- Criterios de aceptación: __main__, flags y BPP_COUNTRY; ejecución sin flags mes UTC anterior real con cobertura sintética aislada.
- Dependencias: F04-01 y sus prerrequisitos; GATE-04; aprobación futura del alcance.
- Método de validación: V-CLI-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-CLI-002 — Fallos y códigos

- Categoría: Unwanted behavior. Prioridad: P0. Fuente: U§10; E cli.py.
- EARS: **If CLI configuration or a critical phase fails, then the CLI shall return its existing nonzero exit code.**
- Justificación: No éxito por importación.
- Criterios de aceptación: 0 marker;1 crítico/Incomplete;2 config/uso;130 interrupción; no mock de carga.
- Dependencias: F04-01 y sus prerrequisitos; GATE-04; aprobación futura del alcance.
- Método de validación: V-CLI-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-REP-001 — Consulta existente

- Categoría: Ubiquitous. Prioridad: P0. Fuente: B§6; U§11.2.
- EARS: **The reporting dashboard shall consume the existing monthly reporting endpoint in the central FastAPI reporting module.**
- Justificación: Única fuente persistida.
- Criterios de aceptación: GET /reporting/monthly-clinic-supply-performance; sin SQL browser, telemetría técnica o recálculo JS.
- Dependencias: F05-01 y sus prerrequisitos; GATE-05; aprobación futura del alcance.
- Método de validación: V-REP-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-REP-002 — Contrato congelado

- Categoría: Ubiquitous. Prioridad: P0. Fuente: B§6; H2; U§§11,13.
- EARS: **The reporting integration shall retain the existing public DTOs, query parameters, error statuses and permission policy.**
- Justificación: Evitar cambios externos.
- Criterios de aceptación: GET mensual month_start opcional; default último pack completo US/UK; OpenAPI backend idéntico.
- Dependencias: F05-01 y sus prerrequisitos; GATE-05; aprobación futura del alcance.
- Método de validación: V-REP-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-DASH-001 — Página obligatoria

- Categoría: Event-driven. Prioridad: P0. Fuente: U§11.
- EARS: **When an authorized business stakeholder accesses /next/reporting, the existing Next.js backoffice shall display the Monthly Clinic Supply Performance Report.**
- Justificación: Pack Markdown no satisface vista.
- Criterios de aceptación: src/app/reporting/page.tsx; basePath /next; acceso desde navegación y URL directa.
- Dependencias: F05-03 y sus prerrequisitos; GATE-05; aprobación futura del alcance.
- Método de validación: V-DASH-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-DASH-002 — Cuatro KPI exactos

- Categoría: Ubiquitous. Prioridad: P0. Fuente: B§2; U§11.3.
- EARS: **The dashboard shall display every briefing KPI using its exact functional name, returned value and unit for each clinic.**
- Justificación: Cobertura 4/4.
- Criterios de aceptación: Tabla clínica con los cuatro encabezados exactos; US/USD y UK/GBP separados, sin total combinado.
- Dependencias: F05-04 y sus prerrequisitos; GATE-05; aprobación futura del alcance.
- Método de validación: V-DASH-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-DASH-003 — Período y dimensiones

- Categoría: Ubiquitous. Prioridad: P1. Fuente: B§4; U§11.3.
- EARS: **The dashboard shall display the response month and clinic-country dimensions of the existing monthly report.**
- Justificación: Interpretación inequívoca.
- Criterios de aceptación: Mes devuelto visible tras selector; no usar mes solicitado como dato confirmado; sin inventar nombres clínicas ni detalle department en DTO.
- Dependencias: F05-04 y sus prerrequisitos; GATE-05; aprobación futura del alcance.
- Método de validación: V-DASH-003, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-DASH-004 — Estados de lectura

- Categoría: Unwanted behavior. Prioridad: P0. Fuente: U§11.4.
- EARS: **If a monthly report is loading, absent, invalid or unavailable, then the dashboard shall show a distinct state without fabricating zero KPI values.**
- Justificación: Cero y ausencia distintos.
- Criterios de aceptación: Loading,404 sin publicación,503 incompleto/no disponible,401 reconectar,403 denegado,422 mes inválido; [] no inventa clínicas.
- Dependencias: F05-05 y sus prerrequisitos; GATE-05; aprobación futura del alcance.
- Método de validación: V-DASH-004, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-DASH-005 — Legibilidad

- Categoría: Ubiquitous. Prioridad: P1. Fuente: B§1; U§11.4.
- EARS: **The dashboard shall present the monthly supply report in a readable and accessible format for business stakeholders.**
- Justificación: Números sin herramientas técnicas.
- Criterios de aceptación: HTML table caption/headers, unidades, foco/teclado, etiqueta mes; sin run UUID/stack/source events en producto.
- Dependencias: F05-04 y sus prerrequisitos; GATE-05; aprobación futura del alcance.
- Método de validación: V-DASH-005, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-SEC-001 — Telemetría protegida

- Categoría: State-driven. Prioridad: P0. Fuente: A; B§7; U§6.2.
- EARS: **While the pipeline accesses telemetry_events, it shall use that table as a read-only source and preserve telemetry ingestion and analysis components.**
- Justificación: Preservar sistema técnico.
- Criterios de aceptación: Sin DDL/índice/mutación telemetry_events, analysis.py ni schemas/captura; hash/diff y permisos de origen.
- Dependencias: F07-01 y sus prerrequisitos; GATE-06; aprobación futura del alcance.
- Método de validación: V-SEC-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-SEC-002 — Acceso vigente

- Categoría: State-driven. Prioridad: P0. Fuente: A; E policies.py; U§11.5.
- EARS: **While the reporting page accesses monthly data, it shall preserve signed-session authentication and the direction/compliance read policy requiring US and UK scopes.**
- Justificación: Mínimo privilegio vigente.
- Criterios de aceptación: Backend autoridad final; no tokens nuevos ni bypass; technology/admin sin read mensual reciben403.
- Dependencias: F05-06 y sus prerrequisitos; GATE-05; aprobación futura del alcance.
- Método de validación: V-SEC-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-SEC-003 — Proxy limitado y autorizado

- Categoría: Ubiquitous. Prioridad: P0. Fuente: A archivos protegidos; E forward.ts.
- EARS: **The frontend reporting integration shall enable only the reviewed monthly GET route after explicit authorization of the protected proxy change.**
- Justificación: Hoy reporting no está en allowlist.
- Criterios de aceptación: No añadir reporting genérico ni POST/PATCH/status; misma auth/no-store/host/timeout; pruebas negativas de otras rutas.
- Dependencias: F05-02 y sus prerrequisitos; GATE-01; aprobación futura del alcance.
- Método de validación: V-SEC-003, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-SEC-004 — Datos y gobernanza

- Categoría: Ubiquitous. Prioridad: P0. Fuente: A; B§7; U§18.
- EARS: **The SDD and validation artifacts shall contain only synthetic non-patient data and shall not claim real-use compliance approval.**
- Justificación: Evitar PHI y falsa certificación.
- Criterios de aceptación: Sin PHI real/simulada, secretos, pacientes ni FX; Claire y base legal/técnica real pendientes antes de uso real.
- Dependencias: F07-01 y sus prerrequisitos; GATE-06; aprobación futura del alcance.
- Método de validación: V-SEC-004, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-OBS-001 — Trazabilidad de fases

- Categoría: Ubiquitous. Prioridad: P1. Fuente: U§§8,13; E observability.py.
- EARS: **The pipeline shall retain run identity, subflow states, phase timings, relevant errors and processed and loaded counts.**
- Justificación: Operación verificable.
- Criterios de aceptación: Jerarquía Prefect local y metadata PostgreSQL existente; reportar metadata pendiente durante caída total.
- Dependencias: F02-04 y sus prerrequisitos; GATE-02; aprobación futura del alcance.
- Método de validación: V-OBS-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-OBS-002 — Caché y retries

- Categoría: State-driven. Prioridad: P1. Fuente: H2; U§§8,13.
- EARS: **While reusable calculation results are cached, the pipeline shall retain regional content-based identity and existing retry, timeout and checkpoint policies.**
- Justificación: No cachear carga/metadata.
- Criterios de aceptación: TTL1h, almacenamiento regional existente, cache hit/miss/corrupto; retries2/1s5s y timeouts60/30/60; subflows0.
- Dependencias: F02-02 y sus prerrequisitos; GATE-02; aprobación futura del alcance.
- Método de validación: V-OBS-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-OBS-003 — Evaluación opcional

- Categoría: Optional feature. Prioridad: P2. Fuente: H2; U§§8.4,12.
- EARS: **Where optional publication evaluation is enabled, the flow shall inspect its returned state without invalidating a verified successful ETL.**
- Justificación: Ya implementada; no inventar nuevo subflow.
- Criterios de aceptación: evaluation_snapshot_task return_state=True; diagnóstico interno; sin nuevo estado HTTP ni ocultar core failure.
- Dependencias: F06-01 y sus prerrequisitos; GATE-06; aprobación futura del alcance.
- Método de validación: V-OBS-003, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-REG-001 — Regresión integral

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§§13,19,24.
- EARS: **The incremental implementation shall preserve Part 2 CLI, reporting, publication, cache, cancellation and technical telemetry behavior.**
- Justificación: No perder resiliencia.
- Criterios de aceptación: Suites existentes aplicables pasan, contratos/hashes conservados salvo nuevos helpers/interfaces internas aprobadas.
- Dependencias: F07-01 y sus prerrequisitos; GATE-06; aprobación futura del alcance.
- Método de validación: V-REG-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-DEL-001 — Evidencias reales

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§18.
- EARS: **The future implementation report shall distinguish observed evidence, expected results, pending checks, limitations and actual results.**
- Justificación: No fabricar aceptación.
- Criterios de aceptación: PIPELINE_PRODUCTION_REPORT.md completado sólo después de ejecución; unit/integration/CLI/SQL/HTTP/captura/gates ligados.
- Dependencias: F07-02 y sus prerrequisitos; GATE-07; aprobación futura del alcance.
- Método de validación: V-DEL-001, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-DEL-002 — Entrega Git revisada

- Categoría: Event-driven. Prioridad: P0. Fuente: A; U§21.
- EARS: **When implementation delivery is prepared, the team shall review scope and validation before separately authorized commit, push and pull-request operations.**
- Justificación: Permiso explícito de operaciones.
- Criterios de aceptación: Mensaje requerido y cuerpo PR completo; URL al tech lead tras permiso de comunicación; ningún merge automático.
- Dependencias: F07-03 y sus prerrequisitos; GATE-07; aprobación futura del alcance.
- Método de validación: V-DEL-002, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

### BPP-DEL-003 — Fin de fase SDD

- Categoría: Ubiquitous. Prioridad: P0. Fuente: U§§2,25; A.
- EARS: **This execution shall stop after generating and reviewing SDD artifacts without implementing runtime features.**
- Justificación: Límite autorizado actual.
- Criterios de aceptación: Sólo nuevo expediente docs; no tests ejecutables, apps, dependencias, migraciones ni protected files editados.
- Dependencias: F07-04 y sus prerrequisitos; GATE-07; aprobación futura del alcance.
- Método de validación: V-DEL-003, descrito en RTM y tasks; inspección o prueba del componente según el criterio.

## Restricciones, riesgos y decisiones pendientes

D3-01: autorizar antes de F05-02 el cambio protegido de `src/lib/api/forward.ts` y actualización de snapshot/tipos. Recomendado: allowlist del único GET mensual; alternativa ruta BFF específica con los mismos controles también requiere permiso; el acceso directo al backend no es una solución autorizada. No se cambia auth del backend.

D3-02: aprobar diseño interno de inputs/outputs y cuatro tasks; mantener firmas existentes con un keyword opcional de validación y conservar formas de retorno. No requiere cambiar HTTP o esquema. Propuesta reversible detallada en plan.

D3-03: habilitar QA PostgreSQL aislada y entorno instalado actual antes de integración; el cluster histórico está detenido. Probar fuente read-only y persistencia sin tocar DB compartida. D3-04: uso real sigue pendiente de Claire/Gobierno del Dato, calendarios, retención y base legal/técnica internacional; no bloquea SDD sintético ni se trata como aprobación obtenida.

No hay discrepancia de fórmula pendiente para caducidad del perfil sintético: la ratificación posterior de H2 conserva lotes distintos. COUNT flags es equivalente sólo bajo invariante canónica, no COUNT filas físicas. Scheduler/calendario avanzado conserva 2027; el manual UTC ya admite meses cerrados de otros años con controles. No introducir SLAs ni porcentajes de cobertura de tests.

## Criterios obligatorios y Definition of Done

Los 33 criterios literales de U§19 se mapean individualmente en RTM, además de todos los EARS. La cobertura documental es distinta del cumplimiento funcional. La futura implementación termina sólo si todos los P0/P1 pasan, GATE-00…07 se cierran con evidencia, comandos literales funcionan, PostgreSQL persiste resultados completos, cuatro KPI se visualizan desde reporting, no existen regresiones ni cambios protegidos sin permiso y la entrega se revisa. P2 puede quedar NOT_APPLICABLE con justificación y aceptación del desarrollador. BLOCKED/NOT_VERIFIED no equivale a DONE.

Esta fase SDD termina con artefactos consistentes, enlaces/IDs/dependencias comprobados y revisión validate-delivery del alcance documental. GATE-01 requiere aprobación humana futura; GATE-02…06 y validación funcional de GATE-07 sólo después de implementar. No hacer commit/push/PR ni comenzar código por completar el SDD.

## Implementación posterior autorizada — estado vigente

El propietario indicó «adlante» tras este SDD. Los estados anteriores conservan
la fase documental. La implementación sintética y sus validaciones terminanPASS;
ver [estado vigente](implementation-status.md), [RTM real](implementation-traceability.md)
y [informe](../../../data/pipelines/PIPELINE_PRODUCTION_REPORT.md).
No commits/push/PR/producción autorizados.
