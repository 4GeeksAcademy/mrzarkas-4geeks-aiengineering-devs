# TASKS — Business Performance Pipeline · Parte 3

Plan futuro: ninguna tarea de implementación se ejecuta durante este SDD. F00-01/02 son discovery observado; F07-04 se cierra sólo tras revisión real. TODO no concede permiso de código. F05-02 BLOCKED hasta D3-01; tareas dependientes TODO no pueden empezar mientras siga ese bloqueo.

## Reglas comunes

Cada ID hereda A/C y las dependencias del plan. Archivos protegidos comunes **P**: CONTEXT/briefing, memory-bank/**, .agents/rules/**, secretos/env, CI/infra/config entornos, auth/autorization/auditoría/conexiones/almacenamiento, migraciones existentes, telemetry_events/analysis/ingesta/schemas/captura y sistemas compartidos. Ninguna tarea los modifica por inferencia. Rutas bajo publicación/reporting con impacto en almacenamiento requieren permiso si hay defecto que demande cambio; su verificación es read-only sobre configuración y sólo escritura de datos de QA futura autorizada. D3-01 delimita la única excepción propuesta del proxy.

Comandos aquí son **previstos**, no ejecutados ahora salvo discovery/revisión documental. Usar Python3.12 instalado actual y PYTHONPATH de checkout cuando el comando existente fuera de central-api lo requiera; el nuevo conftest raíz resolverá sólo sus propios imports. No instalar dependencias en SDD. Pruebas con PostgreSQL, Prefect real o E2E son integración; demostrar propiedad/aislamiento antes de preparar/migrar/limpiar su QA. Sin aislamiento marcar BLOCKED o NOT_VERIFIED, no pasar con mocks.

## Fases y paralelismo

F00 discovery/remediación; F01 contratos; F02 refactor limitado; F03 pruebas; F04 CLI/integración; F05 dashboard; F06 opcionales; F07 entrega. No hay remediación automática de Parte2: ya integrada, cada adaptación está identificada abajo.

F02-01/02/03 son conceptualmente independientes tras F01, pero F02-04 integra secuencialmente. Si editores trabajan sobre orchestration.py, serializar esos cambios. F03-02…06 pueden desarrollarse en paralelo con fixtures acordadas, aunque el archivo único obliga coordinar ediciones. F05-01 puede avanzar con F02/F03; F05-04/05 después de página pueden avanzar independientemente, también con edición coordinada. F04 y F05-06 usan QA separadas o ejecución secuencial. F07-01…03 es secuencial. Esta descripción no ordena crear agentes.

## F00-01 — Inventariar baseline y reconciliar Partes 1/2

- ID: F00-01. Prioridad: P0. Estado: **DONE**.
- Objetivo: Inventariar baseline y reconciliar Partes 1/2.
- Descripción: Registrar ramas/commits, APIs, esquema, fuentes, subflows, cache/errores y evidencias; separar inspectado de ejecutado.
- Dependencias: Ninguna; contexto obligatorio leído.
- Requisitos EARS: BPP-BASE-001, BPP-BASE-002.
- Archivos afectados: Expediente SDD actual; fuentes sólo lectura.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Inventario y matriz distinguen código observado, ejecución histórica y validación pendiente. main=48e2fa8; PR9/10/11 integradas; briefing no rastreado intacto; remoto vivo no verificado.
- Comandos de validación previstos: `git status --short; git branch -vv; git log -15 --oneline; git rev-list --left-right --count main...origin/main; lectura AST/XML`.
- Evidencias esperadas: reconciliation-report.md; main48e2fa8; XML1086 sin fallos inspeccionado; briefing hash intacto.
- Riesgos: Remote-tracking no es verificación de remoto vivo.

## F00-02 — Validar catálogo y reglas ratificadas

- ID: F00-02. Prioridad: P0. Estado: **DONE**.
- Objetivo: Validar catálogo y reglas ratificadas.
- Descripción: Reconciliar cuatro KPIs, eventos/campos, lotes/episodios, cobertura y ruta hasta reporting; ninguna nueva fórmula.
- Dependencias: F00-01.
- Requisitos EARS: BPP-BASE-003.
- Archivos afectados: Expediente SDD; briefing/diseño/metrics.py sólo lectura.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Cuatro filas en catálogo/cobertura; sin KPIs ejecutivos generales, ratios ni FX.
- Comandos de validación previstos: `Revisión B§§2–7 y metrics.py; comparación autorizaciones H2`.
- Evidencias esperadas: Catálogo, cobertura4/4 y D3-01…04 explícitas.
- Riesgos: Campos históricos ausentes permanecen incompletos.

## F01-01 — Aprobar contratos internos y estructura de cálculo

- ID: F01-01. Prioridad: P0. Estado: **TODO**.
- Objetivo: Aprobar contratos internos y estructura de cálculo.
- Descripción: Revisar propuesta del plan: keywords opcionales, retornos compatibles, cuatro helpers y wrappers reales, estados/IO/retries/cache; conservar calculate_metrics para consumidores directos.
- Dependencias: F00-02.
- Requisitos EARS: BPP-ARCH-001, BPP-ARCH-002, BPP-FLOW-005.
- Archivos afectados: Expediente; futuro data/pipelines/business_performance/src/healthcore_business_performance/orchestration.py/metrics.py/kpi_tasks.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Una implementación en healthcore_business_performance y HTTP en app/reporting; Next.js existente. UUID, int, str y error/state documentados; ejecución independiente con request/checkpoint previo. Nombres supply_cost_per_clinic, supply_consumption_volume, critical_stockout_frequency, expiry_risk_count; nombres existentes conservados por reconciliación.
- Comandos de validación previstos: `Inspección de consumidores y tests de firmas actuales; revisión humana GATE-01`.
- Evidencias esperadas: Contrato aprobado, APIs/DTO/grain intactos, sin duplicar fórmulas.
- Riesgos: Nuevos parámetros cambian trazas internas; no presentar aprobación como conseguida.

## F02-01 — Adaptar extracción sin reconstruirla

- ID: F02-01. Prioridad: P0. Estado: **TODO**.
- Objetivo: Adaptar extracción sin reconstruirla.
- Descripción: Reusar extract_task/extract_subflow y snapshot durable; anotar retorno, validar conteo y restricciones existentes; remediar sólo defecto confirmado en data.
- Dependencias: F01-01.
- Requisitos EARS: BPP-EXT-001, BPP-EXT-002, BPP-ARCH-002.
- Archivos afectados: data/pipelines/business_performance/src/healthcore_business_performance/orchestration.py; services/central-api/tests/test_business_subflows.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: UUID, int, str y error/state documentados; ejecución independiente con request/checkpoint previo. Inicio incluido/fin excluido; lecturas de dominio sólo controles existentes; límites sin truncamiento. Copias idénticas dedup; hash conflictivo, histórico NULL y gap mantienen publicación previa.
- Comandos de validación previstos: `python -m pytest services/central-api/tests/test_business_extraction_integration.py services/central-api/tests/test_business_read_bounds.py (QA aislada)`.
- Evidencias esperadas: Snapshot/ventana/RO/dedup/completitud y conteo consistentes.
- Riesgos: Ningún cambio a validador/fuentes protegidas.

## F02-02 — Separar cuatro cálculos y adaptar transformación

- ID: F02-02. Prioridad: P0. Estado: **TODO**.
- Objetivo: Separar cuatro cálculos y adaptar transformación.
- Descripción: Extraer helpers puros desde metrics; añadir cuatro wrappers @task de dominio; conservar cache de pack y checkpoint. El callback cacheable compone wrappers .fn sin serializar eventos en Prefect.
- Dependencias: F01-01.
- Requisitos EARS: BPP-TRF-001, BPP-OBS-002.
- Archivos afectados: data/pipelines/business_performance/src/healthcore_business_performance/metrics.py/kpi_tasks.py/orchestration.py; services/central-api/tests/test_business_metrics.py/test_business_cache*.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Helpers usados tanto por cálculo directo como wrappers .fn; cuatro wrappers reales, no tres pruebas del mismo cálculo. TTL1h, almacenamiento regional existente, cache hit/miss/corrupto; retries2/1s5s y timeouts60/30/60; subflows0.
- Comandos de validación previstos: `python -m pytest services/central-api/tests/test_business_metrics.py services/central-api/tests/test_business_cache.py; pruebas cache cross-process en QA`.
- Evidencias esperadas: Mismo output_hash/Decimal/departamentos con cuatro tasks distintas; TTL/retries intactos.
- Riesgos: No cuatro cálculos completos por KPI ni cache sólo de proyecciones; preservar calculate_metrics(snapshot).

## F02-03 — Validar subflow de carga y destino existente

- ID: F02-03. Prioridad: P0. Estado: **TODO**.
- Objetivo: Validar subflow de carga y destino existente.
- Descripción: Reusar load_task/load_subflow, tipar retorno y conservar transacción/marker; sin migraciones nuevas; datos sólo QA.
- Dependencias: F01-01.
- Requisitos EARS: BPP-LOAD-001, BPP-ARCH-002.
- Archivos afectados: data/pipelines/business_performance/src/healthcore_business_performance/orchestration.py; services/central-api/tests/test_business_schema_contract.py/test_business_publication_integration.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: UUID, int, str y error/state documentados; ejecución independiente con request/checkpoint previo. Tipos/defaults/UNIQUE(clinic_id,month_start) iguales; ninguna migración nueva prevista.
- Comandos de validación previstos: `python -m pytest services/central-api/tests/test_business_schema_contract.py services/central-api/tests/test_business_publication_integration.py (QA aislada)`.
- Evidencias esperadas: Diez columnas, unique/defaults, publicación y rollback verificados.
- Riesgos: Código de publicación protegido si cambio no autorizado: registrar bloqueo antes de editar.

## F02-04 — Coordinar y transmitir resultados explícitamente

- ID: F02-04. Prioridad: P0. Estado: **TODO**.
- Objetivo: Coordinar y transmitir resultados explícitamente.
- Descripción: Padre conserva interfaces: extraer int, pasar expected_records_processed a transformación, validar str UUID y pasarlo a carga. Inspeccionar estados y exigir marker; retener replay/cancelación/metadata.
- Dependencias: F02-01, F02-02, F02-03.
- Requisitos EARS: BPP-FLOW-001, BPP-FLOW-002, BPP-FLOW-003, BPP-FLOW-004, BPP-OBS-001.
- Archivos afectados: data/pipelines/business_performance/src/healthcore_business_performance/orchestration.py; services/central-api/tests/test_business_subflows.py/test_business_orchestration.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Tres hijos reales en Prefect; no reemplazar los existentes; replay ya publicado puede cortocircuitar. expected_records_processed opcional; str UUID de transformación convertido y validado para carga; sin fórmulas en padre. No nuevas globals/datasets/factories globales; ContextVar existente sólo contexto acotado con reset. Estados hijo inspeccionados; carga falsa Completed sin marker falla; no nuevos estados públicos. Jerarquía Prefect local y metadata PostgreSQL existente; reportar metadata pendiente durante caída total.
- Comandos de validación previstos: `python -m pytest services/central-api/tests/test_business_subflows.py services/central-api/tests/test_business_orchestration.py (QA aislada)`.
- Evidencias esperadas: Tres hijos en orden, trace/run/count/duración, fallo crítico y recovery.
- Riesgos: return_state=True no puede ocultar fallos core; adaptaciones de asserts jerarquía justificadas.

## F03-01 — Crear fixtures raíz aisladas y contrato de tests

- ID: F03-01. Prioridad: P0. Estado: **TODO**.
- Objetivo: Crear fixtures raíz aisladas y contrato de tests.
- Descripción: Crear tests/pipelines/test_pipeline.py y conftest local mínimo. Fixtures sintéticas fijas de esquema1.4; importar wrappers y usar .fn sin motor; bloquear conexiones/red/env.
- Dependencias: F01-01.
- Requisitos EARS: BPP-TEST-001, BPP-TEST-002, BPP-TRF-001.
- Archivos afectados: tests/pipelines/test_pipeline.py; tests/pipelines/conftest.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Helpers usados tanto por cálculo directo como wrappers .fn; cuatro wrappers reales, no tres pruebas del mismo cálculo. Cuatro tasks probadas vía .fn, no sólo calculate_metrics ni mocks de la fórmula. IDs/fechas fijos; bloqueadores de IO; no importar fixtures de integración; ninguna lectura .env.
- Comandos de validación previstos: `python -m pytest tests/pipelines/test_pipeline.py --collect-only; python -m pytest tests/pipelines/test_pipeline.py`.
- Evidencias esperadas: Colección exit0, cuatro callable tasks y ningún IO externo.
- Riesgos: pytest raíz no hereda pythonpath de central-api; conftest local agrega sólo rutas existentes sin nuevo pyproject.

## F03-02 — Probar Supply Cost per Clinic

- ID: F03-02. Prioridad: P0. Estado: **TODO**.
- Objetivo: Probar Supply Cost per Clinic.
- Descripción: Test de task .fn con entradas10.25+20.50 y UK7.50; suma exacta y coste inválido; expected manual, no función bajo prueba.
- Dependencias: F02-02, F03-01.
- Requisitos EARS: BPP-TRF-002.
- Archivos afectados: tests/pipelines/test_pipeline.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: 10.25+20.50=30.75 USD; UK 7.50 GBP separado; coste NULL/NaN/float inválido nunca cero.
- Comandos de validación previstos: `python -m pytest tests/pipelines/test_pipeline.py -k supply_cost_per_clinic`.
- Evidencias esperadas: 30.75USD y7.50GBP separados; rechazo NULL/NaN.
- Riesgos: No float ni mezclar países.

## F03-03 — Probar Supply Consumption Volume

- ID: F03-03. Prioridad: P0. Estado: **TODO**.
- Objetivo: Probar Supply Consumption Volume.
- Descripción: Dos salidas de departamentos distintos cantidades9/1; expected2 y detalle1+1; dedup y department inválido.
- Dependencias: F02-02, F03-01.
- Requisitos EARS: BPP-TRF-003.
- Archivos afectados: tests/pipelines/test_pipeline.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Dos eventos con cantidades 9 y 1 producen 2, no 10; departamentos 1+1=2.
- Comandos de validación previstos: `python -m pytest tests/pipelines/test_pipeline.py -k supply_consumption_volume`.
- Evidencias esperadas: Dos eventos no diez unidades; golden documentado.
- Riesgos: No convertir consumo a unidades ni publicar department nuevo en DTO.

## F03-04 — Probar Critical Stockout Frequency

- ID: F03-04. Prioridad: P0. Estado: **TODO**.
- Objetivo: Probar Critical Stockout Frequency.
- Descripción: Probar dos episodios y repetición del mismo hecho; expected2; caso episode_id ausente con error seguro.
- Dependencias: F02-02, F03-01.
- Requisitos EARS: BPP-TRF-004.
- Archivos afectados: tests/pipelines/test_pipeline.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Mismo episode_id no duplica; dos episodios válidos producen 2; episode_id ausente rechaza.
- Comandos de validación previstos: `python -m pytest tests/pipelines/test_pipeline.py -k critical_stockout_frequency`.
- Evidencias esperadas: Count de episodios canónicos, no filas físicas.
- Riesgos: Una observación contradictoria debe fallar, no dedup silenciosa.

## F03-05 — Probar Expiry Risk Count

- ID: F03-05. Prioridad: P0. Estado: **TODO**.
- Objetivo: Probar Expiry Risk Count.
- Descripción: Probar dos lotes, bandera canónica duplicada y lote/producto conflictivo; conservar ratificación H2.
- Dependencias: F02-02, F03-01.
- Requisitos EARS: BPP-TRF-005.
- Archivos afectados: tests/pipelines/test_pipeline.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Lote repetido canónico=1; dos lotes=2; conflicto lote/producto rechaza; no cambiar briefing.
- Comandos de validación previstos: `python -m pytest tests/pipelines/test_pipeline.py -k expiry_risk_count`.
- Evidencias esperadas: Dos lotes=2; lote canónico repetido=1; conflicto rechaza.
- Riesgos: No publicar datasets imposibles ni reinterpretar count de flags.

## F03-06 — Probar defensa, límites y ausencia

- ID: F03-06. Prioridad: P0. Estado: **TODO**.
- Objetivo: Probar defensa, límites y ausencia.
- Descripción: Casos campos ausentes, tipos/nulos, fecha inválida/naive, fuera del mes, duplicate/conflict, scope erróneo, vacío con y sin cobertura; no ratios.
- Dependencias: F02-02, F03-01.
- Requisitos EARS: BPP-TRF-006.
- Archivos afectados: tests/pipelines/test_pipeline.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Casos campos/tipos/nulos/fechas/hash/country; vacío cero sólo cobertura positiva; no denominadores en v1.
- Comandos de validación previstos: `python -m pytest tests/pipelines/test_pipeline.py -k defensive`.
- Evidencias esperadas: Al menos un rechazo malformado; cero sólo cobertura positiva; errores sin payload.
- Riesgos: Expected derivado de guards actuales, no escoger defaults arbitrarios.

## F03-07 — Validar suite literal y oráculos

- ID: F03-07. Prioridad: P0. Estado: **TODO**.
- Objetivo: Validar suite literal y oráculos.
- Descripción: Ejecutar comando raíz sin PG/APIs/Prefect server; revisar docstring KPI/requisito/input/expected/justificación y cuatro tasks distintas.
- Dependencias: F03-02, F03-03, F03-04, F03-05, F03-06.
- Requisitos EARS: BPP-TEST-003, BPP-TEST-004, BPP-TEST-001, BPP-TEST-002.
- Archivos afectados: tests/pipelines/*; evidencias futuras del expediente.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Cuatro tasks probadas vía .fn, no sólo calculate_metrics ni mocks de la fórmula. IDs/fechas fijos; bloqueadores de IO; no importar fixtures de integración; ninguna lectura .env. Comando exacto exit0; ruta de imports local resuelta en conftest acotado; sin pyproject/lock nuevos. Coste/consumo/episodios/lotes con constantes calculadas manualmente y requisito en docstring.
- Comandos de validación previstos: `python -m pytest tests/pipelines/test_pipeline.py`.
- Evidencias esperadas: exit0 y JUnit futuro con mapeo V-TEST/TRF; sin skips obligatorios.
- Riesgos: Entorno Python existente debe contener API y paquete data; no instalación automática en SDD.

## F04-01 — Validar CLI completo hasta SQL y HTTP

- ID: F04-01. Prioridad: P0. Estado: **TODO**.
- Objetivo: Validar CLI completo hasta SQL y HTTP.
- Descripción: Conservar archivo raíz/flags/códigos; ejecutar literal sin flags con BPP_COUNTRY y mes UTC anterior real. Preparar controles/datos sintéticos en PG privado y confirmar marker/SQL/API misma publicación.
- Dependencias: F02-04, F03-07.
- Requisitos EARS: BPP-LOAD-003, BPP-CLI-001, BPP-CLI-002.
- Archivos afectados: data/pipelines/pipeline.py (preservar); services/central-api/tests/test_business_cli*.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: SQL marker/hash/rows y estado durable concuerdan; falso Completed provoca código 1. __main__, flags y BPP_COUNTRY; ejecución sin flags mes UTC anterior real con cobertura sintética aislada. 0 marker;1 crítico/Incomplete;2 config/uso;130 interrupción; no mock de carga.
- Comandos de validación previstos: `python data/pipelines/pipeline.py; python -m pytest services/central-api/tests/test_business_cli_sql_http_e2e.py services/central-api/tests/test_business_cli_defaults.py (QA aislada)`.
- Evidencias esperadas: cwd/comando/exit, tres fases, SQL cuatro KPIs y HTTP del mismo mes; fallos1/2/130.
- Riesgos: No usar reloj falso para demostrar mes anterior real; sin configuración disponible NOT_VERIFIED/BLOCKED.

## F04-02 — Verificar integridad y replay PostgreSQL

- ID: F04-02. Prioridad: P0. Estado: **TODO**.
- Objetivo: Verificar integridad y replay PostgreSQL.
- Descripción: Comparar dos ejecuciones, unique, rollback, fence, source freshness y carga parcial1412/847 input; mantener granularidad12clínicas.
- Dependencias: F02-03, F02-04.
- Requisitos EARS: BPP-LOAD-002, BPP-LOAD-001, BPP-REG-001.
- Archivos afectados: Pruebas existentes services/central-api/tests/test_business_retry_backfill.py/test_business_publication_integration.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Tipos/defaults/UNIQUE(clinic_id,month_start) iguales; ninguna migración nueva prevista. Rollback intacto, replay estable, 1412/847 en staging de entrada, fence y ACK ambiguo preservados. Suites existentes aplicables pasan, contratos/hashes conservados salvo nuevos helpers/interfaces internas aprobadas.
- Comandos de validación previstos: `python -m pytest services/central-api/tests/test_business_retry_backfill.py services/central-api/tests/test_business_publication_integration.py (QA aislada)`.
- Evidencias esperadas: Claves únicas/hash estable/última válida preservada; sin escritura fuente.
- Riesgos: No confundir1412 inputs con1412 clínicas; no DROP/migraciones en sistemas compartidos.

## F05-01 — Revisar contrato reporting y snapshot UI

- ID: F05-01. Prioridad: P0. Estado: **TODO**.
- Objetivo: Revisar contrato reporting y snapshot UI.
- Descripción: Comparar OpenAPI backend con baseline y snapshot/tipos del backoffice; catalogar GET exacto, roles/countries/errores y Decimal. No nuevo endpoint.
- Dependencias: F00-02.
- Requisitos EARS: BPP-REP-001, BPP-REP-002, BPP-SEC-002.
- Archivos afectados: uis/backoffice/contracts/openapi.json/src/lib/api/generated.ts (lectura/diseño); app/reporting lectura.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: GET /reporting/monthly-clinic-supply-performance; sin SQL browser, telemetría técnica o recálculo JS. GET mensual month_start opcional; default último pack completo US/UK; OpenAPI backend idéntico. Backend autoridad final; no tokens nuevos ni bypass; technology/admin sin read mensual reciben403.
- Comandos de validación previstos: `Comparación OpenAPI; pnpm --dir uis/backoffice types:check (tras actualización futura autorizada)`.
- Evidencias esperadas: Diferencia actual reporting ausente en snapshot/proxy identificada; backend congelado.
- Riesgos: No regenerar snapshot con rutas o delta no revisado.

## F05-02 — Habilitar lectura reporting en proxy autorizado

- ID: F05-02. Prioridad: P0. Estado: **BLOCKED**.
- Objetivo: Habilitar lectura reporting en proxy autorizado.
- Descripción: Tras permiso explícito, añadir sólo GET mensual exacto al proxy; actualizar snapshot/tipos con contrato backend actual y probar límites, bearer/no-store/host.
- Dependencias: F01-01, F05-01.
- Requisitos EARS: BPP-SEC-003.
- Archivos afectados: uis/backoffice/src/lib/api/forward.ts; contracts/openapi.json; src/lib/api/generated.ts; tests unitarios del proxy.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: No añadir reporting genérico ni POST/PATCH/status; misma auth/no-store/host/timeout; pruebas negativas de otras rutas.
- Comandos de validación previstos: `pnpm --dir uis/backoffice types:check; pnpm --dir uis/backoffice test -- forward`.
- Evidencias esperadas: GET correcto permitido; POST/PATCH/status y rutas reporting arbitrarias negadas; auth/backend intactos.
- Riesgos: Cambio de conexión/seguridad protegido por A: D3-01 requiere aprobación futura.

## F05-03 — Añadir página y navegación mensual

- ID: F05-03. Prioridad: P0. Estado: **TODO**.
- Objetivo: Añadir página y navegación mensual.
- Descripción: Crear src/app/reporting/page.tsx con SessionProvider y cliente/proxy existente; enlace en AppShell para roles lectores. Ruta efectiva /next/reporting.
- Dependencias: F05-02.
- Requisitos EARS: BPP-DASH-001, BPP-REP-001.
- Archivos afectados: uis/backoffice/src/app/reporting/page.tsx; src/components/app-shell.tsx.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: GET /reporting/monthly-clinic-supply-performance; sin SQL browser, telemetría técnica o recálculo JS. src/app/reporting/page.tsx; basePath /next; acceso desde navegación y URL directa.
- Comandos de validación previstos: `pnpm --dir uis/backoffice typecheck; tests de navegación`.
- Evidencias esperadas: Página accesible por enlace y URL directa sin tocar website o legacy.
- Riesgos: Visibility de enlace no reemplaza autorización; no modificar presentación auth protegida sin permiso.

## F05-04 — Renderizar cuatro KPI y período

- ID: F05-04. Prioridad: P0. Estado: **TODO**.
- Objetivo: Renderizar cuatro KPI y período.
- Descripción: Tabla legible por clínica y país, nombres exactos, unidades y moneda; selector mes y período confirmado visible; formatear sin recalcular/agregar.
- Dependencias: F05-03.
- Requisitos EARS: BPP-DASH-002, BPP-DASH-003, BPP-DASH-005, BPP-SEC-004.
- Archivos afectados: uis/backoffice/src/app/reporting/page.tsx; componentes locales y tests.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Tabla clínica con los cuatro encabezados exactos; US/USD y UK/GBP separados, sin total combinado. Mes devuelto visible tras selector; no usar mes solicitado como dato confirmado; sin inventar nombres clínicas ni detalle department en DTO. HTML table caption/headers, unidades, foco/teclado, etiqueta mes; sin run UUID/stack/source events en producto. Sin PHI real/simulada, secretos, pacientes ni FX; Claire y base legal/técnica real pendientes antes de uso real.
- Comandos de validación previstos: `pnpm --dir uis/backoffice test -- reporting; pnpm --dir uis/backoffice typecheck`.
- Evidencias esperadas: 4/4 KPI con valores DTO, gruposUS/USD UK/GBP, caption/headers/foco y período devuelto.
- Riesgos: JSON number se limita a presentación; no suma/roundtrip financiero en JS ni dependencia nueva.

## F05-05 — Implementar estados de lectura diferenciados

- ID: F05-05. Prioridad: P0. Estado: **TODO**.
- Objetivo: Implementar estados de lectura diferenciados.
- Descripción: Loading, ausencia404, incompleto/no disponible503, cero válido,401/403/422 y vacío; abortar solicitudes antiguas al cambiar mes/desconectar.
- Dependencias: F05-03.
- Requisitos EARS: BPP-DASH-004, BPP-DASH-003.
- Archivos afectados: uis/backoffice/src/app/reporting/page.tsx; tests reporting.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Mes devuelto visible tras selector; no usar mes solicitado como dato confirmado; sin inventar nombres clínicas ni detalle department en DTO. Loading,404 sin publicación,503 incompleto/no disponible,401 reconectar,403 denegado,422 mes inválido; [] no inventa clínicas.
- Comandos de validación previstos: `pnpm --dir uis/backoffice test -- reporting`.
- Evidencias esperadas: Estados sin inventar filas/ceros; resultado previo claramente sin confirmación del mes seleccionado.
- Riesgos: No convertir503en no-data; no mostrar resultados de sesión o mes previo como actuales.

## F05-06 — Validar permisos y dashboard E2E

- ID: F05-06. Prioridad: P0. Estado: **TODO**.
- Objetivo: Validar permisos y dashboard E2E.
- Descripción: Probar direction/compliance scopesUS+UK, denegar scope único/technology/admin/inventory/no sesión; ejecutar CLI->PG->reporting->pantalla con12clínicas sintéticas9/3.
- Dependencias: F05-04, F05-05, F04-01.
- Requisitos EARS: BPP-SEC-002, BPP-DASH-001, BPP-DASH-002, BPP-REP-001.
- Archivos afectados: uis/backoffice/tests/e2e/reporting.spec.ts; services/central-api/tests/test_business_reporting_api_integration.py.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: GET /reporting/monthly-clinic-supply-performance; sin SQL browser, telemetría técnica o recálculo JS. src/app/reporting/page.tsx; basePath /next; acceso desde navegación y URL directa. Tabla clínica con los cuatro encabezados exactos; US/USD y UK/GBP separados, sin total combinado. Backend autoridad final; no tokens nuevos ni bypass; technology/admin sin read mensual reciben403.
- Comandos de validación previstos: `pnpm --dir uis/backoffice test:e2e -- reporting.spec.ts; python -m pytest services/central-api/tests/test_business_reporting_api_integration.py (QA aislada)`.
- Evidencias esperadas: Captura funcional real desde PG y requestsHTTP;4/4 valores/período y401/403 verificados.
- Riesgos: Tokens sólo temporales fuera de capturas/logs; revisión real Claire antes de datos reales.

## F06-01 — Revisar mejoras opcionales previas

- ID: F06-01. Prioridad: P2. Estado: **TODO**.
- Objetivo: Revisar mejoras opcionales previas.
- Descripción: Revisar D§§7–11/13 y preguntas originales sólo si se localizan. Conservar evaluación/caché ya implementadas; no seleccionar nuevo subflow/export/BI sin necesidad y permiso.
- Dependencias: F00-02, F02-04.
- Requisitos EARS: BPP-OBS-003.
- Archivos afectados: Expediente y futuro data/pipelines/PIPELINE_DESIGN.md; tests opcionales existentes.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: evaluation_snapshot_task return_state=True; diagnóstico interno; sin nuevo estado HTTP ni ocultar core failure.
- Comandos de validación previstos: `python -m pytest services/central-api/tests/test_business_optional_evaluation.py (QA aislada); revisión D`.
- Evidencias esperadas: Decisión opcionales: conservar existente; extensión nueva NOT_APPLICABLE si no aprobada.
- Riesgos: No fabricar preguntas de Parte1 ni mejoras para justificar alcance.

## F07-01 — Regresión, seguridad y componentes protegidos

- ID: F07-01. Prioridad: P0. Estado: **TODO**.
- Objetivo: Regresión, seguridad y componentes protegidos.
- Descripción: Ejecutar suites aplicables de Partes1/2/3 y telemetría; comparar contratos/hashes/esquema/fuentes. Revisar diff y datos; cambios proxy sólo con permiso D3-01.
- Dependencias: F03-07, F04-02, F05-06, F06-01.
- Requisitos EARS: BPP-SEC-001, BPP-SEC-004, BPP-REG-001, BPP-OBS-002.
- Archivos afectados: Evidencias y tests existentes; todos los protegidos sólo lectura salvo proxy explícitamente aprobado.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Sin DDL/índice/mutación telemetry_events, analysis.py ni schemas/captura; hash/diff y permisos de origen. Sin PHI real/simulada, secretos, pacientes ni FX; Claire y base legal/técnica real pendientes antes de uso real. TTL1h, almacenamiento regional existente, cache hit/miss/corrupto; retries2/1s5s y timeouts60/30/60; subflows0. Suites existentes aplicables pasan, contratos/hashes conservados salvo nuevos helpers/interfaces internas aprobadas.
- Comandos de validación previstos: `python -m pytest services/central-api/tests (QA aislada); pnpm --dir uis/backoffice test; git diff --check; inspección hash/RO`.
- Evidencias esperadas: Sin fallos/skips obligatorios; telemetry/schema/ingesta/analysis intactos; scan sin PHI/secretos.
- Riesgos: Conteos históricos no acreditan cambios nuevos; no ejecutar suite si aislamiento no probado.

## F07-02 — Completar informe y documentación bilingüe

- ID: F07-02. Prioridad: P0. Estado: **TODO**.
- Objetivo: Completar informe y documentación bilingüe.
- Descripción: Tras implementar completar PIPELINE_PRODUCTION_REPORT.md según estructura del plan, matrices/gates/README inglés/español y diseño con decisiones/evidencias reales.
- Dependencias: F07-01.
- Requisitos EARS: BPP-DEL-001, BPP-DASH-002.
- Archivos afectados: data/pipelines/PIPELINE_PRODUCTION_REPORT.md; data/pipelines/PIPELINE_DESIGN.md; README.md/README.es.md pipeline/reporting/backoffice; expediente.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Tabla clínica con los cuatro encabezados exactos; US/USD y UK/GBP separados, sin total combinado. PIPELINE_PRODUCTION_REPORT.md completado sólo después de ejecución; unit/integration/CLI/SQL/HTTP/captura/gates ligados.
- Comandos de validación previstos: `Revisión enlaces/matrices; git diff --check; validate-delivery del alcance implementado`.
- Evidencias esperadas: Expected/actual/pending/limitaciones separados; CLI/SQL/HTTP/subflows/captura y QA ligados.
- Riesgos: No fabricar resultados ni editar Memory Bank/Rules; no actualizar diseño histórico ahora.

## F07-03 — Preparar commit, PR y comunicación autorizados

- ID: F07-03. Prioridad: P0. Estado: **TODO**.
- Objetivo: Preparar commit, PR y comunicación autorizados.
- Descripción: Preparar staging revisable, mensaje y cuerpo PR del plan. Sólo tras aprobación expresa ejecutar commit/push/PR y comunicar URL al tech lead; merge posterior a revisión sin automático.
- Dependencias: F07-02.
- Requisitos EARS: BPP-DEL-002, BPP-DEL-001.
- Archivos afectados: Git y expediente de entrega futuro; briefing excluido.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: PIPELINE_PRODUCTION_REPORT.md completado sólo después de ejecución; unit/integration/CLI/SQL/HTTP/captura/gates ligados. Mensaje requerido y cuerpo PR completo; URL al tech lead tras permiso de comunicación; ningún merge automático.
- Comandos de validación previstos: `git diff --check; git diff --cached; git status --short; validate-delivery; comandos Git/gh únicamente tras permiso`.
- Evidencias esperadas: Lista archivos obligatorios completa, PR reviewable y URL documentada cuando exista.
- Riesgos: No heredar autorizaciones de PR anteriores; creación/merge/comunicación requieren permisos separados.

## F07-04 — Revisar y cerrar exclusivamente el SDD

- ID: F07-04. Prioridad: P0. Estado: **DONE**.
- Objetivo: Revisar y cerrar exclusivamente el SDD.
- Descripción: Revisión actual de EARS/PLAN/TASKS, matrices,33criterios,links/IDs/deps/diff y validate-delivery; detenerse sin implementar.
- Dependencias: F00-01, F00-02.
- Requisitos EARS: BPP-DEL-003, BPP-BASE-001, BPP-BASE-002, BPP-BASE-003.
- Archivos afectados: Sólo nuevo expediente docs/specs/business-performance-pipeline-part-03/.
- Archivos protegidos: P; cualquier excepción exige autorización expresa y revisión del diff.
- Criterios de aceptación: Inventario y matriz distinguen código observado, ejecución histórica y validación pendiente. main=48e2fa8; PR9/10/11 integradas; briefing no rastreado intacto; remoto vivo no verificado. Cuatro filas en catálogo/cobertura; sin KPIs ejecutivos generales, ratios ni FX. Sólo nuevo expediente docs; no tests ejecutables, apps, dependencias, migraciones ni protected files editados.
- Comandos de validación previstos: `Validación documental estática de IDs/enlaces/dependencias; git diff --check; git status --short`.
- Evidencias esperadas: delivery-review.md y recommendation READY WITH CONDITIONS; contenido protegido intacto.
- Riesgos: DONE sólo para revisión documental, no todos los gates de futura implementación.

## Implementación posterior autorizada — estado vigente

El propietario indicó «adlante» tras este SDD. Los estados anteriores conservan
la fase documental. La implementación sintética y sus validaciones terminanPASS;
ver [estado vigente](implementation-status.md), [RTM real](implementation-traceability.md)
y [informe](../../../data/pipelines/PIPELINE_PRODUCTION_REPORT.md).
No commits/push/PR/producción autorizados.
