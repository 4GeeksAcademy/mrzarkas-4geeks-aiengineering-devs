# Discovery y reconciliación — Parte 3

Fecha 2026-12-30. Inspección no destructiva del checkout. No se ejecutó ETL, pruebas de integración, SQL de una DB ni dashboard. Se leyeron documentos/código, AST/modelos/configuración y XML históricos. Estado de la implementación nueva: pendiente. La recomendación del SDD es **READY WITH CONDITIONS**.

## Fuentes consultadas y límites

CONTEXT→AGENTS→product-context→technology-stack→current-state en ese orden; índice Memory Bank/convenciones, Rules01…09/índice, skills/README y validate-delivery; README raíz, docs, services/central-api/reporting, backoffice y data/pipelines/business_performance/raw/process/eval. No hay AGENTS adicionales encontrados por inventario de archivos. Se leyeron briefing, solicitud adjunta, docs/telemetry/ejercicio01…04 y plan/specs/tasks de telemetría; SDD Parte1/Parte2, PIPELINE_DESIGN y revisiones/planes de traslado/subflows/caducidad/UTC. Código CLI, orchestration, metrics, extraction, transformation, modelos/publication y reporting/router/schemas/policies/servicio; tests métricas/subflows/CLI y helpers de QA; Next config/AppShell/cliente/proxy/snapshot/tipos/package.

`healthcore-BRIEFING.md` es la ruta real (casing distinto al pedido). Es preexistente, no rastreado y protegido; no se modifica ni añade. Hash SHA256 `81a5a688dd280ee11a975e7862d6d533ab8f8b9a58ead4ffaee404e358b945da`. Su enlace español y autorreferencia no tienen equivalente encontrado: documentar sin arreglar original. No hay enunciado independiente recuperado de Parte1 del pipeline; fuentes H1/diseño histórico conservadas, no reconstruir preguntas. Parte2 oficial recuperada en `docs/specs/business-performance-pipeline-part-02/official-statement.md`. Parte3 proviene del adjunto actual; ejercicio01–04 corresponden al hito previo de telemetría.

## Git y aislamiento

Inicio: rama main, HEAD48e2fa8, sólo `?? healthcore-BRIEFING.md`, sin staged ni unstaged tracked. Partes2/subflows/pack integradas PR9=67420af; traslado PR10=6e84af8; resiliencia/CLI/UTC PR11=48e2fa8. Diseño1e419e4, subflows71e9def, packe1eeb7e, traslado6f4c9c1, resiliencia684d9f5 y UTC3ed7728 están en ascendencia de main.

`git rev-list --left-right --count main...origin/main` dio0/0; refs locales estaban alineadas. `git ls-remote origin refs/heads/main` falló exit128 por DNS github.com: sincronización viva **NOT_VERIFIED**, no inferir remoto actualizado. No pull/fetch/merge ni operación destructiva. Se creó rama `feature/business-performance-pipeline-production` desde48e2fa8; el intento sandbox no pudo escribir ref y la escalación autorizó esa creación reversible. Cambios de esta sesión sólo expediente nuevo. Briefing sigue intacto y fuera staging.

## Estado real de Partes 1 y 2

Parte1: diseño,24requisitos/18tareas históricos, ADR PostgreSQL y autorizaciones sintéticas disponibles; sus estados cronológicos contradictorios no niegan código posterior. El enunciado original independiente no recuperado impide afirmar aceptación literal completa por parte del docente.

Parte2: implementación integrada, CLI raíz instalado, cuatro KPI, destino PostgreSQL, cache regional, diagnóstico opcional, retries/leases/cancelación, reporting completo y manual UTC. Historial y fuentes concuerdan con cierre sintético. `closure-full-tests.xml` inspeccionado:1086testcase,0failure,0error,0skipped. `closure-calendar-tests.xml`:6casos sin fallos/errores/skips. Son evidencia histórica de otro entorno/ejecución, no nuevas pruebas ni estado de una DB actual; cluster anterior detenido conforme closure-cleanup-check. El incremento de subflows/pack de Parte3 histórico también está integrado, pero no contiene dashboard solicitado ahora ni suite raíz de tasks KPI distintas.

## Inventario técnico

| Componente | Observado | Límite / acción futura |
|---|---|---|
| Flow principal | business_performance_flow @flow, padre _business_performance | Mantener coordinador/metadata/marker/replay |
| Subflows | extract_subflow,transform_subflow,load_subflow @flow reales | Inputs UUID; outputs int,str,int sin anotación explícita; no transmiten count/transformref como dependencia actual |
| Extracción | extract_task,extract_business_events,load_snapshot | Snapshot RO/read bounds/calendario/cobertura/dedup y persistencia reporting, conservar |
| Transformación | transform_task/transform_business_metrics/calculate_metrics | Cálculo puro completo único; faltan4wrappers KPI independientemente testeables |
| Carga | load_task/publish_business_metrics/read_publication | Atomicidad/upsert/fence/freshness/marker/recovery, no reconstruir |
| Reintentos | ETL retries2, delays1/5s sólo transitorios; hijos/padre0 | Permanentes Incomplete; no multiplicar capas |
| Timeouts | Extracción60s,transform30s,carga60s,cálculo30s,optional10s | Valores existentes, no SLA nuevo |
| Caché | calculate_metrics_task cache_key_fn, TTL1h, JSON/result/keys regionales | Hash contenido/instancia/entorno/país/ventana/versiones; corrompido refresca; carga/metadata no cacheadas |
| Estado/observabilidad | requests/executions/diagnostics/ContextVars y Prefect hierarchy | Contexto acotado no dataset global; metadata pendiente en caída total |
| Opcional | evaluation_snapshot_task, return_state=True inspeccionado | No nueva feature necesaria; preservar Completed cuando marker válido |
| CLI | data/pipelines/pipeline.py delega cli.main instalado, __main__ | Flagscountry/month/run/key,BPP_COUNTRY,0/1/2/130; manual UTC ampliado; scheduler2027 no cambiado |
| PostgreSQL | modelos reporting, destino10columnas/UNIQUE(clinic_id,month_start), linaje aparte | Esquema/modelos inspeccionados; DB viva NOT_VERIFIED; no nuevas migraciones |
| Reporting | app/reporting router/service; requests.monthly_pack | GET mensual completoUS/UK; status,POST202/poll ya existen; no calcular en UI/API |
| Tests | services/central-api/tests/test_business_metrics.py y test_business_subflows.py, suites CLI/PG/cache | Métricas puras existentes importan golden/control desde módulos de integración; no reutilizar ese acoplamiento en nueva suite aislada |
| Dashboard negocio | No src/app/reporting/page.tsx ni otra vista del pack mensual encontrada | Nueva página obligatoria, Markdown board_pack no sustituye |
| Frontend | Next16.4.5,React19.3.1,TS5.9.3,pnpm; basePath/next | Conservar tecnología/localización, sin framework nuevo |
| Proxy/contrato UI | modules en forward excluye reporting; snapshot/generated sin rutas reporting | Prerrequisito protegido D3-01: sólo GET mensual autorizado |
| pyproject/uv.lock | services/central-api; Prefect3.9.5; package Hatch force-include | No existen en raíz; tests raíz requieren imports acotados, no otro entorno |
| data/raw/process/eval | Directorios/README de datos/evaluación | No fuente CSV requerida ni lógica de cálculo duplicada allí |

## Matriz de reconciliación

Estados describen evidencia actual; IMPLEMENTED por código no significa pruebas actuales de infraestructura aprobadas. NOT_VERIFIED identifica verificación operacional ausente.

| Requisito | Fuente | Implementación | Evidencia | Estado | Acción |
|---|---|---|---|---|---|
| Diseño Parte1 | H1/D | Diseño/SDD histórico presentes | Git1e419e4; docs/specs/business-performance-pipeline | IMPLEMENTED | Preservar; enunciado independiente no localizado |
| Integración Parte2/main | U§4 | PR9/10/11 integradas | Git main48e2fa8/log/refs | IMPLEMENTED | Base main, no merge duplicado |
| Sincronización remoto vivo | U§4 | refs locales0/0, DNS falla | git ls-remote exit128 | NOT_VERIFIED | Verificar antes de operación Git futura |
| Archivo CLI raíz | U§10/H2 | __main__ y cli.main presentes | pipeline.py; commit684d9f5 | IMPLEMENTED | Conservar; no recrear |
| CLI exacto con PG | U§10 | Implementado con marker, pruebas previas | XML6 y cierre1086 | NOT_VERIFIED | Revalidar después del refactor en QA propia |
| Manual UTC fuera2027 | H2 cierre | utc-months-v1 en extracción/metrics |3ed7728/closure-authorization y tests | IMPLEMENTED | No reabrir bloqueo2026 histórico; calendario avanzado sigue2027 |
| Tres hijos @flow | U§8 | Tres hijos reales actuales | AST orchestration, tests subflows | IMPLEMENTED | Adaptación limitada, no reconstrucción |
| Outputs tipados/paso explícito | U§§8,15.2 | int/str/int inferidos; UUID constante en llamadas | orchestration._business_performance | PARTIALLY_IMPLEMENTED | Tipar/validar count y referencia compatible F02 |
| Cuatro KPI y fuentes suficientes sintéticas | B/D | calculate_metrics/supply schemas/source_closure | metrics/golden/autorizaciones | IMPLEMENTED | Validar con fixtures, no modificar fuentes |
| Null/gaps/dedup/reglas | D/U§9 | Rechazos/cobertura/dedup/country precisos | metrics.py y tests existentes | IMPLEMENTED | Preservar y probar nuevas tasks |
| Caducidad count vs distinct | B§§2/4/H2 | Lotes distintos ratificados, flag canónico | autorización2026-12-30 y metrics | IMPLEMENTED | Documentar equivalencia condicionada, no cambiar fórmula |
| Tasks KPI distintas y unitarias raíz | U§9 | Sólo task cacheable de cálculo completo; archivo raíz ausente | rg/Path/AST | NOT_IMPLEMENTED | Cuatro wrappers reales y suite aislada F02/F03 |
| Comando unitario literal | U§9.4 | tests/pipelines no existe | Path(tests).exists false | NOT_IMPLEMENTED | conftest acotado y comando exacto futuro |
| Persistencia/schema/idempotencia | B§5 | reporting destino/checkpoints/marker/locks | modelos y migraciones0024; históricos | IMPLEMENTED | No cambios de tabla; integración pendiente |
| PG vivo con misma publicación | U§§10/18 | No DB inspeccionada esta sesión | Sólo XML/modelos | NOT_VERIFIED | QA aislada, SQL/HTTP misma publicación |
| Reporting central | B§6 | DTO/rutas/policies exactas | router/schemas/policies | IMPLEMENTED | No nuevo módulo servidor ni endpoint |
| Ruta services/reporting literal | B/U | app/reporting es equivalente central autorizado | D traslado y PR10 | NOT_APPLICABLE | Mantener ubicación equivalente, no duplicar árbol |
| Snapshot/proxy UI | U§11 | Excluye reporting | forward.ts/modules y OpenAPI UI | NOT_IMPLEMENTED | Prerrequisito nuevo con permiso D3-01 |
| Implementar proxy ahora | A/U§2 | No autorizado en SDD | Alcance explícito docs-only | BLOCKED | Sólo plan; permiso futuro antes deF05-02 |
| Dashboard business | U§11 | Pack Markdown sí; página no | board_pack y inventario Next | NOT_IMPLEMENTED | F05 nueva funcionalidad obligatoria |
| Framework/dashboard técnico | U§6.2 | Next existente; técnicos separados | next.config,layout,telemetry | IMPLEMENTED | No sustituir/mezclar |
| Cache/optional/retries | H2/U§§8,12 | Implementados | orchestration/computation_cache/diagnostics | IMPLEMENTED | Regresión y conservación, no feature nueva |
| Esquema nuevo de destino | U§6.1 | No necesario;0024 ya normalizó | models/0024/B§5 | NOT_APPLICABLE | No generar migración |
| Gobernanza uso real | A/B§7 | Sin autorización real de pipeline | MemoryBank/autorizaciones sintéticas | BLOCKED | Mantener sintético; Claire/base legal antes uso real |
| Entrega PR actual | U§21/A | Sin permiso de commit/push/PR en SDD | Encargo docs-only | NOT_APPLICABLE | Preparar tareas futuras, no operar Git |

## Inventario funcional y cobertura

[Catálogo completo y cobertura KPI](kpi-coverage-matrix.md): nombres exactos, destinatario, fórmula/unidad/ventana/campos/reglas/nulos/destino/task/endpoint/dashboard. Cuatro KPI, no KPIs generales de CONTEXT. Coste Decimal, consumo por eventos/departamento, cruces por episodio y lotes distintos. Sin ratio/denominador ni FX. Origen telemetry_events y cuatro tipos; tablas de inventario y controles sólo reconciliación, no fuente alternativa inventada.

## Riesgos/decisiones y orden recomendado

D3-01 proxy protegido requiere permiso; D3-02 diseño interno debe aprobarse; D3-03 QA necesaria para evidencia nueva; D3-04 gobierno real fuera del prototipo. No preguntar de nuevo decisiones PostgreSQL, Next, cache/lotes ya ratificadas. No déficit confirmado de coste/eventos de Parte2; históricos sin datos siguen Incomplete. F00→F01→F02/F03→F04→F05→F06→F07, con paralelismo conceptual del plan. No comenzar implementación por este reporte.
