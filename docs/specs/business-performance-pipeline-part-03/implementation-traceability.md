# Trazabilidad vigente de implementación

ResultadoPASSpara prototipo sintético local. Fuentes/requisitos/criterios originales
permanecen en spec/RTM; esta tabla añade evidencia real. No afirma Git/producción.
Tests de integración55 y subflows3 son subconjuntos de regresión, no sumas de
cobertura. Todo P0/P1 está implementado/verificado en su alcance; P2 conserva la
evaluación opcional existente. DEL003 se evalúa sobre la faseSDD histórica, no
como prohibición retroactiva de la implementación posterior autorizada.

| EARS | Fuente | Tarea | Método / criterio | Evidencia real | Gate | Estado |
|---|---|---|---|---|---|---|
| BPP-BASE-001 | U§§3–5; A | F00-01 | Inventario y matriz distinguen código observado, ejecución histórica y validación pendiente. | reconciliation-report.md / implementation-authorization.md / Git48e2fa8 | GATE-00 | PASS |
| BPP-BASE-002 | U§4; A | F00-01 | main=48e2fa8; PR9/10/11 integradas; briefing no rastreado intacto; remoto vivo no verificado. | reconciliation-report.md / implementation-authorization.md / Git48e2fa8 | GATE-00 | PASS |
| BPP-BASE-003 | B§§2–4; U§5.2 | F00-02 | Cuatro filas en catálogo/cobertura; sin KPIs ejecutivos generales, ratios ni FX. | reconciliation-report.md / implementation-authorization.md / Git48e2fa8 | GATE-00 | PASS |
| BPP-ARCH-001 | U§§6–8; D§5 | F01-01 | Una implementación en healthcore_business_performance y HTTP en app/reporting; Next.js existente. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-01 | PASS |
| BPP-ARCH-002 | U§§8,15.2 | F01-01 | UUID, int, str y error/state documentados; ejecución independiente con request/checkpoint previo. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-01 | PASS |
| BPP-FLOW-001 | U§§8,19 | F02-04 | Tres hijos reales en Prefect; no reemplazar los existentes; replay ya publicado puede cortocircuitar. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-02 | PASS |
| BPP-FLOW-002 | U§8 | F02-04 | expected_records_processed opcional; str UUID de transformación convertido y validado para carga; sin fórmulas en padre. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-02 | PASS |
| BPP-FLOW-003 | U§8 | F02-04 | No nuevas globals/datasets/factories globales; ContextVar existente sólo contexto acotado con reset. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-02 | PASS |
| BPP-FLOW-004 | U§§8,10 | F02-04 | Estados hijo inspeccionados; carga falsa Completed sin marker falla; no nuevos estados públicos. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-02 | PASS |
| BPP-FLOW-005 | U§8.5 | F01-01 | Nombres supply_cost_per_clinic, supply_consumption_volume, critical_stockout_frequency, expiry_risk_count; nombres existentes conservados por reconciliación. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-01 | PASS |
| BPP-EXT-001 | B§3; U§8.1; D§4 | F02-01 | Inicio incluido/fin excluido; lecturas de dominio sólo controles existentes; límites sin truncamiento. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-02 | PASS |
| BPP-EXT-002 | D§§7–8; U§8.1 | F02-01 | Copias idénticas dedup; hash conflictivo, histórico NULL y gap mantienen publicación previa. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-02 | PASS |
| BPP-TRF-001 | U§§8.2,9,13 | F02-02 | Helpers usados tanto por cálculo directo como wrappers .fn; cuatro wrappers reales, no tres pruebas del mismo cálculo. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-02 | PASS |
| BPP-TRF-002 | B§§2–4; D§3 | F03-02 | 10.25+20.50=30.75 USD; UK 7.50 GBP separado; coste NULL/NaN/float inválido nunca cero. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-03 | PASS |
| BPP-TRF-003 | B§§2–4; D§3 | F03-03 | Dos eventos con cantidades 9 y 1 producen 2, no 10; departamentos 1+1=2. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-03 | PASS |
| BPP-TRF-004 | B§2; D D02 | F03-04 | Mismo episode_id no duplica; dos episodios válidos producen 2; episode_id ausente rechaza. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-03 | PASS |
| BPP-TRF-005 | B§§2,4; D D03; H2 autorización | F03-05 | Lote repetido canónico=1; dos lotes=2; conflicto lote/producto rechaza; no cambiar briefing. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-03 | PASS |
| BPP-TRF-006 | U§9.3; D§13 | F03-06 | Casos campos/tipos/nulos/fechas/hash/country; vacío cero sólo cobertura positiva; no denominadores en v1. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-03 | PASS |
| BPP-LOAD-001 | B§5; U§§6.1,8.3 | F02-03 | Tipos/defaults/UNIQUE(clinic_id,month_start) iguales; ninguna migración nueva prevista. | cli-evidence.json; full-tests.xml; dashboard-report.json | GATE-04 | PASS |
| BPP-LOAD-002 | B§5; D§7; U§8.3 | F04-02 | Rollback intacto, replay estable, 1412/847 en staging de entrada, fence y ACK ambiguo preservados. | cli-evidence.json; full-tests.xml; dashboard-report.json | GATE-04 | PASS |
| BPP-LOAD-003 | D§10; U§10 | F04-01 | SQL marker/hash/rows y estado durable concuerdan; falso Completed provoca código 1. | cli-evidence.json; full-tests.xml; dashboard-report.json | GATE-04 | PASS |
| BPP-TEST-001 | U§9 | F03-01 | Cuatro tasks probadas vía .fn, no sólo calculate_metrics ni mocks de la fórmula. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-03 | PASS |
| BPP-TEST-002 | U§9.1 | F03-01 | IDs/fechas fijos; bloqueadores de IO; no importar fixtures de integración; ninguna lectura .env. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-03 | PASS |
| BPP-TEST-003 | U§9.4 | F03-07 | Comando exacto exit0; ruta de imports local resuelta en conftest acotado; sin pyproject/lock nuevos. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-03 | PASS |
| BPP-TEST-004 | U§9.2 | F03-07 | Coste/consumo/episodios/lotes con constantes calculadas manualmente y requisito en docstring. | unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml | GATE-03 | PASS |
| BPP-CLI-001 | U§10; H2 | F04-01 | __main__, flags y BPP_COUNTRY; ejecución sin flags mes UTC anterior real con cobertura sintética aislada. | cli-evidence.json; full-tests.xml; dashboard-report.json | GATE-04 | PASS |
| BPP-CLI-002 | U§10; E cli.py | F04-01 | 0 marker;1 crítico/Incomplete;2 config/uso;130 interrupción; no mock de carga. | cli-evidence.json; full-tests.xml; dashboard-report.json | GATE-04 | PASS |
| BPP-REP-001 | B§6; U§11.2 | F05-01 | GET /reporting/monthly-clinic-supply-performance; sin SQL browser, telemetría técnica o recálculo JS. | dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json | GATE-05 | PASS |
| BPP-REP-002 | B§6; H2; U§§11,13 | F05-01 | GET mensual month_start opcional; default último pack completo US/UK; OpenAPI backend idéntico. | dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json | GATE-05 | PASS |
| BPP-DASH-001 | U§11 | F05-03 | src/app/reporting/page.tsx; basePath /next; acceso desde navegación y URL directa. | dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json | GATE-05 | PASS |
| BPP-DASH-002 | B§2; U§11.3 | F05-04 | Tabla clínica con los cuatro encabezados exactos; US/USD y UK/GBP separados, sin total combinado. | dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json | GATE-05 | PASS |
| BPP-DASH-003 | B§4; U§11.3 | F05-04 | Mes devuelto visible tras selector; no usar mes solicitado como dato confirmado; sin inventar nombres clínicas ni detalle department en DTO. | dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json | GATE-05 | PASS |
| BPP-DASH-004 | U§11.4 | F05-05 | Loading,404 sin publicación,503 incompleto/no disponible,401 reconectar,403 denegado,422 mes inválido; [] no inventa clínicas. | dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json | GATE-05 | PASS |
| BPP-DASH-005 | B§1; U§11.4 | F05-04 | HTML table caption/headers, unidades, foco/teclado, etiqueta mes; sin run UUID/stack/source events en producto. | dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json | GATE-05 | PASS |
| BPP-SEC-001 | A; B§7; U§6.2 | F07-01 | Sin DDL/índice/mutación telemetry_events, analysis.py ni schemas/captura; hash/diff y permisos de origen. | implementation-static-checks.json; cli-evidence.json; dashboard-e2e.txt; implementation-authorization.md | GATE-06 | PASS |
| BPP-SEC-002 | A; E policies.py; U§11.5 | F05-06 | Backend autoridad final; no tokens nuevos ni bypass; technology/admin sin read mensual reciben403. | implementation-static-checks.json; cli-evidence.json; dashboard-e2e.txt; implementation-authorization.md | GATE-05 | PASS |
| BPP-SEC-003 | A archivos protegidos; E forward.ts | F05-02 | No añadir reporting genérico ni POST/PATCH/status; misma auth/no-store/host/timeout; pruebas negativas de otras rutas. | implementation-static-checks.json; cli-evidence.json; dashboard-e2e.txt; implementation-authorization.md | GATE-01 | PASS |
| BPP-SEC-004 | A; B§7; U§18 | F07-01 | Sin PHI real/simulada, secretos, pacientes ni FX; Claire y base legal/técnica real pendientes antes de uso real. | implementation-static-checks.json; cli-evidence.json; dashboard-e2e.txt; implementation-authorization.md | GATE-06 | PASS |
| BPP-OBS-001 | U§§8,13; E observability.py | F02-04 | Jerarquía Prefect local y metadata PostgreSQL existente; reportar metadata pendiente durante caída total. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-02 | PASS |
| BPP-OBS-002 | H2; U§§8,13 | F02-02 | TTL1h, almacenamiento regional existente, cache hit/miss/corrupto; retries2/1s5s y timeouts60/30/60; subflows0. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-02 | PASS |
| BPP-OBS-003 | H2; U§§8.4,12 | F06-01 | evaluation_snapshot_task return_state=True; diagnóstico interno; sin nuevo estado HTTP ni ocultar core failure. | full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py | GATE-06 | PASS |
| BPP-REG-001 | U§§13,19,24 | F07-01 | Suites existentes aplicables pasan, contratos/hashes conservados salvo nuevos helpers/interfaces internas aprobadas. | full-tests.xml; ui-tests.txt; contract-checks.json; implementation-static-checks.json | GATE-06 | PASS |
| BPP-DEL-001 | U§18 | F07-02 | PIPELINE_PRODUCTION_REPORT.md completado sólo después de ejecución; unit/integration/CLI/SQL/HTTP/captura/gates ligados. | PIPELINE_PRODUCTION_REPORT.md; pull-request-draft.md; implementation-delivery-review.md; SDD original preservado | GATE-07 | PASS |
| BPP-DEL-002 | A; U§21 | F07-03 | Mensaje requerido y cuerpo PR completo; URL al tech lead tras permiso de comunicación; ningún merge automático. | PIPELINE_PRODUCTION_REPORT.md; pull-request-draft.md; implementation-delivery-review.md; SDD original preservado | GATE-07 | PASS |
| BPP-DEL-003 | U§§2,25; A | F07-04 | Sólo nuevo expediente docs; no tests ejecutables, apps, dependencias, migraciones ni protected files editados. | PIPELINE_PRODUCTION_REPORT.md; pull-request-draft.md; implementation-delivery-review.md; SDD original preservado | GATE-07 | PASS |

## Criterios33del enunciado

LosAC3-01…33se conservan en traceability-matrix.md; cada uno hereda los resultados
reales del EARS correspondiente de arriba. Git sólo preparado,no operaciones.

- AC3-01: PASS — El flow principal invoca al menos tres subflows @flow; BPP-FLOW-001; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-02: PASS — Existe subflow de extracción; BPP-FLOW-001; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-03: PASS — Existe subflow de transformación; BPP-FLOW-001; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-04: PASS — Existe subflow de carga; BPP-FLOW-001; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-05: PASS — Cada subflow tiene inputs y outputs explícitos; BPP-ARCH-002; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-06: PASS — Los subflows pueden ejecutarse independientemente; BPP-ARCH-002; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-07: PASS — El flow principal actúa como coordinador; BPP-FLOW-002; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-08: PASS — No se introduce estado global mutable entre subflows; BPP-FLOW-003; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-09: PASS — Los nombres utilizan vocabulario de HealthCore; BPP-FLOW-005; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-10: PASS — Existe tests/pipelines/test_pipeline.py; BPP-TEST-001; unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml.
- AC3-11: PASS — Al menos tres tasks de transformación distintas probadas; BPP-TEST-001; unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml.
- AC3-12: PASS — Tests unitarios usan fixtures en memoria; BPP-TEST-002; unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml.
- AC3-13: PASS — Unitarias sin PostgreSQL ni APIs externas; BPP-TEST-002; unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml.
- AC3-14: PASS — Al menos un test defensivo; BPP-TRF-006; unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml.
- AC3-15: PASS — Al menos un test matemático de KPI; BPP-TEST-004; unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml.
- AC3-16: PASS — python -m pytest tests/pipelines/test_pipeline.py funciona; BPP-TEST-003; unit-tests.xml; tests/pipelines/test_pipeline.py; full-tests.xml.
- AC3-17: PASS — Conserva entrypoint CLI Parte2; BPP-CLI-001; cli-evidence.json; full-tests.xml; dashboard-report.json.
- AC3-18: PASS — python data/pipelines/pipeline.py ejecuta ETL completo; BPP-CLI-001; cli-evidence.json; full-tests.xml; dashboard-report.json.
- AC3-19: PASS — PostgreSQL continúa persistencia; BPP-LOAD-001; cli-evidence.json; full-tests.xml; dashboard-report.json.
- AC3-20: PASS — telemetry_events permanece sin modificaciones; BPP-SEC-001; implementation-static-checks.json; cli-evidence.json; dashboard-e2e.txt; implementation-authorization.md.
- AC3-21: PASS — services/telemetry/analysis.py permanece sin modificaciones (equivalente app/telemetry/analysis.py); BPP-SEC-001; implementation-static-checks.json; cli-evidence.json; dashboard-e2e.txt; implementation-authorization.md.
- AC3-22: PASS — No altera contrato ingesta telemetría; BPP-SEC-001; implementation-static-checks.json; cli-evidence.json; dashboard-e2e.txt; implementation-authorization.md.
- AC3-23: PASS — Dashboard dentro uis/backoffice; BPP-DASH-001; dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json.
- AC3-24: PASS — Dashboard consume services/reporting (equivalente central app/reporting); BPP-REP-001; dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json.
- AC3-25: PASS — Dashboard muestra todos KPI briefing; BPP-DASH-002; dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json.
- AC3-26: PASS — Nombres KPI coinciden briefing; BPP-DASH-002; dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json.
- AC3-27: PASS — Período visible; BPP-DASH-003; dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json.
- AC3-28: PASS — KPI proceden de datos persistidos reales del entorno sintético; BPP-REP-001; dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json.
- AC3-29: PASS — Dashboard comprensible para stakeholder; BPP-DASH-005; dashboard-e2e.txt; dashboard.png; ui-tests.txt; ui-types.txt; ui-typecheck.txt; ui-build.txt; contract-checks.json.
- AC3-30: PASS — Permisos y controles existentes respetados; BPP-SEC-002; implementation-static-checks.json; cli-evidence.json; dashboard-e2e.txt; implementation-authorization.md.
- AC3-31: PASS — Mejoras opcionales seleccionadas justificadas; BPP-OBS-003; full-tests.xml; subflow-contract-tests.xml; orchestration.py; metrics.py/kpi_tasks.py.
- AC3-32: PASS — Existen evidencias de validación; BPP-DEL-001; PIPELINE_PRODUCTION_REPORT.md; pull-request-draft.md; implementation-delivery-review.md; SDD original preservado.
- AC3-33: PASS — Entrega preparada para revisión PR; BPP-DEL-002; PIPELINE_PRODUCTION_REPORT.md; pull-request-draft.md; implementation-delivery-review.md; SDD original preservado.
