# TASKS — remediación incremental y pruebas pendientes

[SPEC](spec.md) · [PLAN](plan.md) · [RTM](traceability-matrix.md).

18 tareas ordenadas por fases/dependencias. T01 es auditoría documental completada; ninguna implementación se marca hecha en esta sesión. Las tareas T04–06/T09/T12–15 verifican capacidades existentes: sólo un defecto confirmado justifica modificarlas. T02 bloquea exclusivamente caducidad y conformidad integral; no reconstruir código conforme. T07–08/T10–11 son deltas ausentes/defectuosos; G0/G2 antes de desarrollo. T18 es preparación condicionada, no permiso Git.

El estado de requisitos en SPEC describe el baseline; el estado de tarea describe trabajo futuro/documental. Los tests V son escenarios propuestos; ampliar tests existentes antes de crear duplicados. Rangos V-XXX-001..NNN corresponden a IDs individuales de la RTM, no evidencia agregada.

# # BPP2-T01 — F00: Auditar baseline y cláusulas oficiales

- **Descripción:** Sólo inspección documental: identificar capacidades conformes, ausencias, incumplimientos y pruebas pendientes; conservar historia/Parte3 y copia oficial.
- **Requisitos EARS:** BPP2-ARC-001, BPP2-ARC-002, BPP2-ARC-003, BPP2-ARC-004, BPP2-ARC-005, BPP2-ARC-006, BPP2-ARC-007, BPP2-ARC-008, BPP2-EXT-002, BPP2-EXT-003, BPP2-TRF-005, BPP2-TRF-009, BPP2-LOD-001, BPP2-API-004, BPP2-SEC-004, BPP2-REG-002, BPP2-TST-005, BPP2-TST-006
- **Dependencias:** —
- **Ficheros afectados:** Expediente SDD nuevo; lecturas de fuentes/código/Git, sin modificarlo
- **Aceptación:** Todos los91IDs y O§§1–27/checklist enlazados; baseline/briefing preservados.
- **Tests:** Comprobaciones documentales enlaces/IDs/copia/diff, no suite runtime
- **Evidencia esperada:** Git/sha256 y RTM/reconciliación
- **Estado:** COMPLETED_DOCUMENTATION
- **Gate de autorización:** Encargo documental autorizado; sin operación Git

# # BPP2-T02 — F00: Resolver conflicto de caducidad

- **Descripción:** Preparar definición exacta B/D/código y ejemplos; ratificar A equivalencia bajo invariante o B count flags antes de cualquier modificación.
- **Requisitos EARS:** BPP2-TRF-004
- **Dependencias:** T01
- **Ficheros afectados:** reconciliation-report.md; futuro registro de decisión en expediente
- **Aceptación:** Decisión expresa de D2-05 y alcance de pruebas/contratos; no cambio de fórmula todavía.
- **Tests:** V-TRF-004: comparación independiente y prueba invariante/casos discrepantes futura
- **Evidencia esperada:** Decisión aprobada y golden esperado
- **Estado:** BLOCKED
- **Gate de autorización:** G1: aprobación expresa de resolución; fórmulas/contratos no inferidos

# # BPP2-T03 — F01: Verificar runtime e imports sin nueva dependencia

- **Descripción:** Comprobar entorno Python3.12/uv frozen/Prefect3.9.5 e imports del paquete instalado; concretar configuración y autorización para cache/diagnósticos. No ejecutar uv add si dependency ya existe.
- **Requisitos EARS:** BPP2-ARC-003, BPP2-CLI-002
- **Dependencias:** T01; G0
- **Ficheros afectados:** services/central-api/pyproject.toml/uv.lock (lectura); wheel actual; futuros cli/runtime del paquete
- **Aceptación:** Imports raíz funcionan desde instalación; lock intacto; ninguna segunda app/env/SDK.
- **Tests:** Smoke import de rueda aislada y V-CLI-002; comparación lock
- **Evidencia esperada:** Versiones/entry points y plan de configuración autorizado
- **Estado:** PENDING_AUTHORIZATION
- **Gate de autorización:** G0; G2 para cambios de configuración/almacenamiento; deps nuevas fuera de alcance

# # BPP2-T04 — F02: Verificar extracción y diseñar límites efectivos

- **Descripción:** Reusar snapshot/whitelist/dedup/controles. Probar RO/quality; diseñar bounds previos a materialización en misma transacción sin editar telemetry. Si no existe vía compatible, documentar dependencia separada.
- **Requisitos EARS:** BPP2-EXT-001, BPP2-EXT-004, BPP2-EXT-005, BPP2-EXT-006, BPP2-EXT-007, BPP2-EXT-008, BPP2-EXT-009
- **Dependencias:** T03
- **Ficheros afectados:** data/pipelines/business_performance/src/healthcore_business_performance/extraction.py; services/central-api/tests/test_business_extraction_integration.py; sin cambios telemetry/source_closure
- **Aceptación:** Ventana parametrizada y snapshot consistente; vacío con/sin cobertura; cap no trunca ni limita sólo después de hidratar.
- **Tests:** V-EXT-001..009; PostgreSQL SELECT-only y dataset sintético sobre cap
- **Evidencia esperada:** SQL/counts/hash fuente antes/después; diseño D2-06 y métricas QA
- **Estado:** PENDING
- **Gate de autorización:** G0; autorización de conexión/config si aplica; fuente fuera de alcance

# # BPP2-T05 — F02: Verificar KPI existentes y remediar sólo caducidad aprobada

- **Descripción:** Reusar calculate_metrics. Validar cuatro fórmulas y edge cases; sólo implementar el delta de D2-05 si decisión exige cambio, con compatibilidad Parte3.
- **Requisitos EARS:** BPP2-TRF-001, BPP2-TRF-002, BPP2-TRF-003, BPP2-TRF-006, BPP2-TRF-007, BPP2-TRF-008
- **Dependencias:** T02 para caducidad; T04
- **Ficheros afectados:** data/pipelines/business_performance/src/healthcore_business_performance/metrics.py sólo si D2-05; services/central-api/tests/test_business_metrics.py
- **Aceptación:** Golden independiente, null/overflow/UTC/dedup/monedas/department correctos; ninguna redefinición silenciosa.
- **Tests:** V-TRF-001..009; ningún test de ratio inventado
- **Evidencia esperada:** Tabla esperado/obtenido y decisión; hash output estable fuera del delta aprobado
- **Estado:** BLOCKED_FOR_EXPIRY
- **Gate de autorización:** G0+G1 para fórmula; otras pruebas tras G0

# # BPP2-T06 — F02: Verificar esquema/carga y rollback existentes

- **Descripción:** Reusar0024/modelos/upsert/marker; ejecutar pruebas aisladas y corregir sólo defecto confirmado dentro de alcance aprobado, sin recrear destino.
- **Requisitos EARS:** BPP2-LOD-002, BPP2-LOD-003, BPP2-LOD-004, BPP2-LOD-005
- **Dependencias:** T04,T05
- **Ficheros afectados:** data/pipelines/business_performance/src/healthcore_business_performance/publication.py sólo si defecto; services/central-api/tests/test_business_schema_contract.py/test_business_publication_integration.py; migrations existentes lectura
- **Aceptación:** 10columnas/types/unique/defaults; UUID estable; publicación atómica y rollback intacto.
- **Tests:** V-LOD-001..005; SQL aislado y ACK ambiguo
- **Evidencia esperada:** information_schema y comparación completa publicación antes/después
- **Estado:** PENDING
- **Gate de autorización:** G0; ningún cambio a migraciones existentes; defecto protegido requiere autorización

# # BPP2-T07 — F03: Remediar retries y añadir task opcional

- **Descripción:** Clasificar causas transitorias/permanentes antes de wrapping; conservar policies externas explícitas. Añadir evaluation_snapshot_task después de marker, return_state=True e inspección; no reemplazar subflows/pack.
- **Requisitos EARS:** BPP2-RES-001, BPP2-RES-002, BPP2-RES-003, BPP2-RES-004, BPP2-RES-006, BPP2-RES-007, BPP2-RES-008, BPP2-RES-009
- **Dependencias:** T03,T06; interfaz de diagnóstico definida en T03, persistencia posterior en T10
- **Ficheros afectados:** data/pipelines/business_performance/src/healthcore_business_performance/orchestration.py/evaluation.py; services/central-api/tests/test_business_orchestration.py y nuevas pruebas opcionales
- **Aceptación:** Permanente1intento, transitorio3máximo por ejecución, doble capa documentada; optionalFailed no afecta marker ni estado negocio.
- **Tests:** V-RES-001..009; inyección IO/transitorio/permanente/state/ACK
- **Evidencia esperada:** Estados Prefect, contadores, resultado diagnóstico seguro para T10 y fuente intacta
- **Estado:** PENDING_AUTHORIZATION
- **Gate de autorización:** G0+G2 para output/diagnósticos; no fuentes/auth cambiadas

# # BPP2-T08 — F03: Añadir caché sólo al cálculo reusable

- **Descripción:** Separar cálculo cacheable de checkpoint de transform_task; cache_key_fn completa, TTL1h, persistencia local de índice/resultados por país y entorno; verificar viable cross-process3.9.5.
- **Requisitos EARS:** BPP2-CCH-001, BPP2-CCH-002, BPP2-CCH-003, BPP2-CCH-004, BPP2-CCH-005, BPP2-CCH-006, BPP2-CCH-007, BPP2-CCH-008
- **Dependencias:** T03,T05; G2
- **Ficheros afectados:** data/pipelines/business_performance/src/healthcore_business_performance/orchestration.py/transformation.py y adapter runtime local; services/central-api/tests nuevos cache
- **Aceptación:** Hit con runUUIDdistinto; invalidación contenido/versión/control; checkpoint/carga/meta ejecutados siempre; guard sintético/Cloud conservado.
- **Tests:** V-CCH-001..008 y V-TST-003; dos procesos reales Prefect y resultado corrupto
- **Evidencia esperada:** Clave/hit/miss/expiración/result storage/SQL markers sanitizados
- **Estado:** PENDING_AUTHORIZATION
- **Gate de autorización:** G0+G2config/almacenamiento; si exige infra externa proponer antes, no instalar

# # BPP2-T09 — F04: Verificar idempotencia y carrera CLI/API

- **Descripción:** Reusar jobs/publication/request_key/leases/fencing; tests simultáneos y ventanas solapadas, reejecución/revisiones/tardíos. No reimplementar guard existente.
- **Requisitos EARS:** BPP2-IDM-001, BPP2-IDM-002, BPP2-IDM-003, BPP2-IDM-004, BPP2-IDM-005, BPP2-IDM-006, BPP2-IDM-007
- **Dependencias:** T06,T08; prueba integrada CLI/API en T15, después de T11
- **Ficheros afectados:** data/pipelines/business_performance/src/healthcore_business_performance/jobs.py/publication.py/requests.py sólo ante defecto; services/central-api/tests business concurrency/retry
- **Aceptación:** Una publicación por clave; viejo token no sobrescribe nuevo; nuevas metadata sin nuevas claves negocio.
- **Tests:** V-IDM-001..007: primitivas PostgreSQL y dos procesos del dispatcher; caso CLI/API real se completa en T15 tras T11; no sleeps como sincronización única
- **Evidencia esperada:** Filas/UUID/hashes/fences/409 y snapshots frescos
- **Estado:** PENDING
- **Gate de autorización:** G0; datos aislados; no cambios al dominio/fuente

# # BPP2-T10 — F04: Registrar diagnósticos secundarios y verificar metadata

- **Descripción:** Reusar requests/executions/checkpoints; añadir sólo auxiliar diagnostics aprobado para optional/cache/origin, con nueva migración autorizada y metadata separada del rollback.
- **Requisitos EARS:** BPP2-RES-005, BPP2-MET-001, BPP2-MET-002, BPP2-MET-003, BPP2-MET-004, BPP2-MET-005, BPP2-MET-006, BPP2-MET-007, BPP2-MET-008
- **Dependencias:** T03,T06,T07; interfaz definida antes en T03
- **Ficheros afectados:** data/pipelines/business_performance/src/healthcore_business_performance/observability.py/evaluation.py; services/central-api/app/reporting/models.py y nueva revisión Alembic sólo trasG2; tests observability
- **Aceptación:** Inicio/fin/count/status/error por ejecución; optionalFailed durable y Completed público intacto; caída total reconoce metadata pendiente y recupera.
- **Tests:** V-MET-001..008; rollback/cancelación/restart y fallo registro secundario
- **Evidencia esperada:** SQL de ejecuciones/diagnósticos, tiempos y correlación Prefect
- **Estado:** PENDING_AUTHORIZATION
- **Gate de autorización:** G0+G2almacenamiento/auditoría; Claire para retención/privacidad real; jamás editar0025

# # BPP2-T11 — F05: Añadir entrada CLI raíz que reutiliza runtime

- **Descripción:** Crear pipeline.py delegado y cli.main finito; registrar/claim solicitud existente, invocar flow actual y esperar marker; no duplicar scheduling/SQL/ETL.
- **Requisitos EARS:** BPP2-CLI-001, BPP2-CLI-002, BPP2-CLI-003, BPP2-CLI-004, BPP2-CLI-005, BPP2-CLI-006
- **Dependencias:** T03,T07,T08,T10
- **Ficheros afectados:** data/pipelines/pipeline.py; data/pipelines/business_performance/src/healthcore_business_performance/cli.py/local_runner.py sólo adaptación mínima; tests CLI
- **Aceptación:** Comandos raíz python/uv; default mes anterior y región explícita; configuración inválida2, crítico1, válido/optionalFailed0;2026no simulado.
- **Tests:** V-CLI-001..006 y V-TST-004; proceso real con package instalado y PG aislado
- **Evidencia esperada:** Comando/cwd/exit/output sanitizado y SQL/publicación
- **Estado:** PENDING
- **Gate de autorización:** G0; configuración regional nueva requiereG2; .env intocable

# # BPP2-T12 — F06: Verificar API existente y contratos Parte3

- **Descripción:** Ejecutar tres operaciones+polling, no-run/roles/errores/default/202durable/restart/event-loop; remediar sólo bug confirmado sin alterar contratos.
- **Requisitos EARS:** BPP2-API-001, BPP2-API-002, BPP2-API-003, BPP2-API-005, BPP2-API-006, BPP2-API-007
- **Dependencias:** T09,T10,T11
- **Ficheros afectados:** services/central-api/tests/test_business_reporting_api_integration.py; router/DTO lectura; data/pipelines/business_performance/src/healthcore_business_performance/requests.py si defecto
- **Aceptación:** JSON exacto mensual/RunStatus/receipt, no warnings nuevos; GETnoETL; POSTnoespera; auth/scopes y durabilidad preservados.
- **Tests:** V-API-001..007; OpenAPI/HTTP/async concurrency
- **Evidencia esperada:** Contrato OpenAPI antes/después y HTTP status/headers/dataset
- **Estado:** PENDING
- **Gate de autorización:** G0; cambio de contrato o seguridad requiere permiso adicional expreso

# # BPP2-T13 — F07: Verificar seguridad y delimitar revisión real

- **Descripción:** Probar origenRO/ámbitos/allowlists/credenciales ocultas; registrar si cambios de retención/auditoría/acceso requieren Claire; sin promover datos reales.
- **Requisitos EARS:** BPP2-SEC-001, BPP2-SEC-002, BPP2-SEC-003, BPP2-SEC-005
- **Dependencias:** T07,T08,T10,T12
- **Ficheros afectados:** services/central-api/tests seguridad/reporting; expediente decisiones; no auth/env/infra
- **Aceptación:** Sólo sintético; ningún secreto/PHI real o simulada; no fallback regional; gobierno real explícitamente pendiente.
- **Tests:** V-SEC-001..005 y V-EXT-001; inspección diff/artefactos y test roles
- **Evidencia esperada:** Scan redacted y evidencia de permisos; revisión Claire cuando aplique
- **Estado:** PENDING_REAL_GOVERNANCE
- **Gate de autorización:** G0; Claire si impacto protegido; desarrollo sintético no acredita uso real

# # BPP2-T14 — F07: Ejecutar regresión telemetría y Parte3

- **Descripción:** Reusar tests existentes de telemetry/report/subflows/board_pack y source hashes; no modificar ni deshabilitar Parte3.
- **Requisitos EARS:** BPP2-REG-001, BPP2-REG-003, BPP2-REG-004
- **Dependencias:** T05,T07,T08,T11,T12
- **Ficheros afectados:** services/central-api/tests/test_telemetry_report.py/test_business_subflows.py/test_business_board_pack.py; expediente evidencias
- **Aceptación:** Handlers/event schemas/frontend unchanged; hierarquía/ref/hash/marker Parte3 y Markdown mensual iguales salvo delta explícito aprobado.
- **Tests:** V-REG-001..004; suite enfocada y fuente antes/después
- **Evidencia esperada:** JUnit y hashes/contratos; no inferir dashboard visual inexistente
- **Estado:** PENDING
- **Gate de autorización:** G0; cualquier cambio de telemetría requiere alcance separado

# # BPP2-T15 — F07: Cerrar evidencias integrales y RTM

- **Descripción:** PGnuevo y dataset12clínicas9/3 calculado independientemente; CLI->SQL->API->pack y fault matrix; asociar cadaV con resultado, no sumar suites históricas.
- **Requisitos EARS:** BPP2-TST-001, BPP2-TST-002, BPP2-TST-003, BPP2-TST-004
- **Dependencias:** T04..T14; D2-05 cerrado
- **Ficheros afectados:** services/central-api/tests y harness reporting aislado; expediente resultados/RTM futuro
- **Aceptación:** Todos V aplicables ejecutados; cero fallos/skips obligatorios; cache cross-process y concurrencia reales; checklist oficial completo.
- **Tests:** V-TST-001..004 y todasV; aislamiento probado antes de correr
- **Evidencia esperada:** JUnit/SQL/HTTP/CLI/caché y mapa testcase->ID
- **Estado:** PENDING
- **Gate de autorización:** G0+G3; operaciones de datos sólo QAaislada; no env compartido

# # BPP2-T16 — F08: Completar documentación controlada del incremento

- **Descripción:** Ampliar diseño con CLI/cadencia/cache/opcional/decisiones; actualizar README inglés/español locales de uso afectado. Conservar historia y no tocar briefing.
- **Requisitos EARS:** BPP2-CLI-006, BPP2-TST-005, BPP2-TST-006
- **Dependencias:** T02,T15
- **Ficheros afectados:** data/pipelines/PIPELINE_DESIGN.md; README.md/README.es.md de pipeline/reporting/API si uso cambia; expediente
- **Aceptación:** Docs describen comportamiento probado y límites2027/gobernanza; fórmulas/contratos sólo conforme decisión aprobada.
- **Tests:** Enlaces/IDs/fences/consistencia bilingüe y RTM
- **Evidencia esperada:** Diff documental final y decisiones/versiones
- **Estado:** PENDING_IMPLEMENTATION
- **Gate de autorización:** G0; cambios de decisiones relevantes/diseño requieren aprobación; esta sesión no edita diseño

# # BPP2-T17 — F08: Revisar entrega documental y futura implementación

- **Descripción:** Aplicar validate-delivery de forma read-only a criterios del alcance; separar PASSdelSDD de BLOCKEDimplementación. Futura entrega se revisa de nuevo tras pruebas.
- **Requisitos EARS:** BPP2-ARC-008, BPP2-SEC-004, BPP2-TST-005, BPP2-TST-006
- **Dependencias:** T01 actual; T15,T16 para runtime futuro
- **Ficheros afectados:** Informe en este expediente autorizado por solicitud SDD; ninguna corrección por skill
- **Aceptación:** AC01–10 y criterios de sesión evidenciados; BLOCKEDnoPASSruntime; diff autorizado.
- **Tests:** Auditoría documental actual; validate-delivery actual y futura
- **Evidencia esperada:** delivery-review.md; commands/status y limitaciones
- **Estado:** COMPLETED_DOCUMENTATION; revisión funcional futura PENDING
- **Gate de autorización:** Skill no concede permisos; reporte autorizado como evidencia documental

# # BPP2-T18 — F08: Preparar revisión Git sólo si se solicita

- **Descripción:** Proponer partición runtime/cache/opcional/tests/docs y branch; comprobar diff/status/preexistentes. No ejecutar commit/push/PR en esta sesión.
- **Requisitos EARS:** BPP2-SEC-004, BPP2-TST-006
- **Dependencias:** T17PASSdelalcance correspondiente
- **Ficheros afectados:** Gitlectura y futuro plan en expediente; briefing fuera staging
- **Aceptación:** Ninguna operación protegida por inferencia; commit sólo aprobación expresa y validacionesPASS.
- **Tests:** git diff --check/status/refs y revisión staging futura
- **Evidencia esperada:** Plan concreto reviewable y autorización explícita si se solicita
- **Estado:** NOT_AUTHORIZED
- **Gate de autorización:** G4 y autorización expresa separada commit/push/PR/merge/despliegue


# # Incremento posterior autorizado: «comienza»

La tabla anterior conserva el plan/baseline de la sesión SDD. Ver [estado de implementación](implementation-status.md): T03runtime/packaging verificado; T07clasificación completada, opcional pendienteG2; T11CLI configurada implementada y verificada con Prefect/PostgreSQL y comando exacto; T02caducidad y T08/T10protegidos siguen pendientes de respuestas. Suite enfocada69PASS más1caso independiente de CLIexacta, no suite completa ni suma con60unitarias.


## Revisión posterior vigente —2026-12-30

Este contenido conserva el baseline/historia. La ratificación y autorización posterior cierran G1/G2; ver [conformidad vigente](current-compliance.md), [autorización](authorization-2026-12-30.md) y [revisión del incremento autorizado](resilience-delivery-review.md). Los estados anteriores no describen el runtime actual. Se mantiene la limitación de calendario2027 y el alcance exclusivamente sintético.
