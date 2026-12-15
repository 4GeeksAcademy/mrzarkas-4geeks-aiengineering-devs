# Tasks — Telemetry Event Storage

## Ejecución vigente — revisión 2026-12-14/15

Rama `feature/telemetry-event-storage`, baseline `3208eaaaad5c9708436ba554fe6f1502b9f2992d`. El núcleo está integrado; no se programan de nuevo las tareas de implementación TEL-T02–05. [Plan actual](revalidation-plan-2026-12-15.md), [auditoría](functional-audit-2026-12-14.md) y [spec](spec.md) distinguen evidencia histórica y revalidación pendiente.

| Tarea | Dependencia / alcance | Criterio y evidencia | Estado de esta revisión |
| --- | --- | --- | --- |
| TEL-R00 | G0, discovery; sólo documentos | RV-AC-01/02, baseline y auditoría | VERIFIED_FOR_DOCUMENTARY_SCOPE |
| TEL-R01 | R00; revisión SDD/plan/matriz | RV-AC-03/04/05/06, diff y checks documentales | VERIFIED_FOR_DOCUMENTARY_SCOPE |
| TEL-R02 | R01; autorización concreta para recursos QA | «adelante» al plan concreto,guards/IDs/labels/tmpfs/puertos | VERIFIED |
| TEL-R03 | R02; DB temporal nueva, migraciones/seeds/test full | PostgreSQL16/full849,0skips,90storage incluidos,migraciones/roles/pool | TESTED / VERIFIED |
| TEL-R04 | R03; contenedor QA Next sin red y fuentes ro | Node24.21.0,73Vitest,types:check/typecheck PASS,hashes intactos | TESTED / VERIFIED |
| TEL-R05 | R03/04; DB E2E fresca/red propia/API/Next/proxy/Chrome | Chrome in/out201,técnicolegacy200,SQLindependiente saldo4 | VERIFIED_FOR_EXISTING_SURFACES |
| TEL-R06 | R03–05; sólo limpieza de recursos propios autorizados | 4containers/red retirados,QAauto-retirado,run_dir eliminado;previos intactos | VERIFIED |
| TEL-R07 | R03–06; evidencia y revisión de entrega actual | Informe/JSON/JUnit nuevos,saneados;validate-delivery final | VERIFIED_FOR_LOCAL_SYNTHETIC_SCOPE |

R02–06 fueron autorizadas mediante «adelante» y ejecutadas el2026-12-15 sin cambios de producto. [Informe actual](revalidation-report-2026-12-15.md),[resultados](revalidation-results-2026-12-15.json),[JUnit nuevo](revalidation-backend-tests-2026-12-15.xml). Una prueba fallida no activaría automáticamente reparaciones; no hubo fallos. AUD-01 queda fuera: E2E cubre inventario Next y técnico legacy,sin afirmar captura general Next corregida. Commits/push/PR/activación compartida no forman parte de la secuencia.

## Incremento Next autorizado — 2026-12-15

Incremento posterior Next autorizado el2026-12-15,con evidencia propia en [next-origin-fix-2026-12-15.md](next-origin-fix-2026-12-15.md): TEL-R08 aplica elparche ocho rutas;TEL-R09 valida Node78/Next78/tipos/build/Chromegeneral/SQL ylegacy;TEL-R10 limpia cincocontainers/red/imagen/run_dir yrevisa entrega. R08/09 ejecutadas yverificadas,R10limpieza yrevisión final PASS. La activación habitual yGitcommit/push/PR no están autorizados.

Autorización posterior «ejecuta1y2»: TEL-R11 prepara/revisa candidata/recovery/dry-run;TEL-R12 activa sóloNext,compruebaHTTP/Chrome/SQL/negocio/preservaciónylimpeza. R11/12ejecutadas,verificadas yrevisiónfinalPASS según [activación](next-activation-2026-12-15.md),[evidencia](next-activation-results-2026-12-15.json);revisión finaldelincremento completada. Elproxyse recargó porIPnueva,sinrecreación nicambio deconfig. Commit/push/PR siguen fuera delalcance.

## Registro histórico — diseño y entrega del 2026-12-09

Las tareas/estados siguientes conservan la historia; expresiones «primera ejecución», «actual» o «primer trabajo de código» dentro de este registro se refieren a aquella entrega, no a la revisión del 2026-12-14.

Registro inicial de primera ejecución: sólo discovery/SDD. Los estados iniciales siguientes describen esta entrega; no confundir evidencia del stub con persistencia implementada. Antes de cualquier implementación están TEL-T00-01–04. La aprobación de TypeAdapter/ACK no autoriza el SDD completo.

Convención de rutas de implementación: relativas a `services/central-api/`. VERIFIED exige evidencia actual; DOCUMENTED no es IMPLEMENTED. Las dependencias con aprobación o entorno aislado son gates, no autorizaciones por aparecer en el plan. Ninguna tarea exige código nuevo por defecto si el repositorio ya resuelve la capacidad.

## TEL-T00-01 — Auditoría del estado Git

- Objetivo: Auditoría del estado Git.
- Requisitos EARS: TEL-GIT-001,004,005,006.
- Dependencias: Ninguna.
- Archivos afectados previstos: Sin cambios: Git y documentación de contexto.
- Criterios de aceptación: Estado completo limpio, origen main y no cambios preexistentes; preservar trabajo.
- Tests: TEST-GIT-001,003.
- Evidencia esperada: discovery Git Baseline & Branch Readiness; status/diff/refs.
- Estado inicial: **VERIFIED**.

## TEL-T00-02 — Verificación de integración de fases anteriores

- Objetivo: Verificación de integración de fases anteriores.
- Requisitos EARS: TEL-GIT-002,003,005.
- Dependencias: TEL-T00-01.
- Archivos afectados previstos: Sin cambios: historial y contratos/código previos.
- Criterios de aceptación: Fetch; main/origin iguales; tips ancestros y componentes presentes/paridad.
- Tests: TEST-GIT-002.
- Evidencia esperada: SHAs, ancestor=True, tabla de componentes y paridad 1.3.0.
- Estado inicial: **VERIFIED**.

## TEL-T00-03 — Creación y validación de rama de trabajo

- Objetivo: Creación y validación de rama de trabajo.
- Requisitos EARS: TEL-GIT-001,002,004,005,006.
- Dependencias: TEL-T00-02.
- Archivos afectados previstos: Sólo referencias Git; discovery.md.
- Criterios de aceptación: No rama previa; main actualizado ff-only; rama nueva del SHA correcto, sin commits.
- Tests: TEST-GIT-001,004.
- Evidencia esperada: pull Already up to date, switch, HEAD/main/origin SHA.
- Estado inicial: **VERIFIED**.

## TEL-T00-04 — Verificación funcional del stub sobre baseline

- Objetivo: Verificación funcional del stub sobre baseline.
- Requisitos EARS: TEL-GIT-002; TEL-STO-008.
- Dependencias: TEL-T00-03.
- Archivos afectados previstos: Sin producto: harness temporal, evidence.md.
- Criterios de aceptación: Módulo real JS conecta/context 200/events 200, ACK exacto y cero retries; sin DB compartida.
- Tests: BASE-HTTP-001; TEST-012 baseline.
- Evidencia esperada: HTTP loopback 2 recibidos, cola 0; 78 Python y 75 Node.
- Estado inicial: **VERIFIED**.

## TEL-T00-05 — Discovery, contratos, ADK y SDD

- Objetivo: Discovery, contratos, ADK y SDD.
- Requisitos EARS: TEL-STO-001–010; TEL-NFR-001–007.
- Dependencias: TEL-T00-04.
- Archivos afectados previstos: docs/specs/telemetry-event-storage/*.md.
- Criterios de aceptación: Arquitectura/fuentes/bloqueos/decisiones, 3 entregables, ADR y cobertura; aprobación SDD pendiente.
- Tests: DOC-001; review validate-delivery.
- Evidencia esperada: Expediente y reporte documental; ninguna persistencia implementada.
- Estado inicial: **DOCUMENTED**.

## TEL-T01-01 — Fijar contrato y gates de implementación

- Objetivo: Fijar contrato y gates de implementación.
- Requisitos EARS: TEL-STO-002,005,008; TEL-NFR-001.
- Dependencias: TEL-T00-05.
- Archivos afectados previstos: Documentación; sin schemas/frontend; futura tests/test_telemetry_storage.py.
- Criterios de aceptación: Registrar revisiones autorizadas 002/005; aprobar SDD/sinks/alcance protegido y entorno aislado antes de código.
- Tests: TEST-012,013.
- Evidencia esperada: Autorización explícita SDD y manifiesto de hashes baseline.
- Estado inicial: **PENDING_SDD_AUTHORIZATION**.

## TEL-T02-01 — Adaptador de validación individual y mapping puro

- Objetivo: Adaptador de validación individual y mapping puro.
- Requisitos EARS: TEL-STO-001,002,003,010; TEL-NFR-002,003,007.
- Dependencias: TEL-T01-01.
- Archivos afectados previstos: app/telemetry/{storage_schemas,validation,mapping}.py; tests/test_telemetry_storage_mapping.py.
- Criterios de aceptación: TypeAdapter existente sin cambios de modelo; allowlist de 39; UTC/Decimal/metadata/minimización/límites deterministas.
- Tests: TEST-003,004,006,014.
- Evidencia esperada: Pruebas con inputs sintéticos y diff sin frontend/modelo/contrato.
- Estado inicial: **NOT_STARTED**.

## TEL-T03-01 — Nueva tabla y migración PostgreSQL

- Objetivo: Nueva tabla y migración PostgreSQL.
- Requisitos EARS: TEL-STO-009,010; TEL-NFR-004.
- Dependencias: TEL-T02-01.
- Archivos afectados previstos: app/telemetry/models.py; app/db/models/__init__.py; alembic/versions/0014_telemetry_events.py.
- Criterios de aceptación: Head confirmado; upgrade aditivo con 8 columnas/defaults/CHECK/3 índices; ninguna tabla previa modificada.
- Tests: TEST-007,009.
- Evidencia esperada: DDL revisado y catálogos PostgreSQL real aislado.
- Estado inicial: **NOT_STARTED**.

## TEL-T04-01 — Repositorio bulk y servicio transaccional

- Objetivo: Repositorio bulk y servicio transaccional.
- Requisitos EARS: TEL-STO-003,004,005,007; TEL-NFR-004,007.
- Dependencias: TEL-T03-01.
- Archivos afectados previstos: app/telemetry/{repository,storage}.py; tests/test_telemetry_storage_repository.py.
- Criterios de aceptación: cero execute sin válidos; una SQL multirow por lote; commit antes de stored; rollback y sesión cerrada.
- Tests: TEST-001–005,008,009.
- Evidencia esperada: Spies+SQL real y filas visibles en segunda sesión tras commit.
- Estado inicial: **NOT_STARTED**.

## TEL-T04-02 — Conectar sinks internos existentes

- Objetivo: Conectar sinks internos existentes.
- Requisitos EARS: TEL-STO-004,007,009,010; TEL-NFR-005,007.
- Dependencias: TEL-T04-01; aprobación alcance sinks TEL-T01-01.
- Archivos afectados previstos: app/telemetry/{storage_sink,server,diagnostic_producer}.py; tests/test_telemetry_storage.py.
- Criterios de aceptación: Misma API async/colas/triggers/timeouts; allowlist trusted interna; commit y fallos sin alterar negocio/recursión.
- Tests: TEST-010,015.
- Evidencia esperada: Eventos internos persistidos y rollback/timeout con auditoría negocio intacta.
- Estado inicial: **NOT_STARTED**.

## TEL-T05-01 — Sustituir HTTP stub conservando autorización y ACK

- Objetivo: Sustituir HTTP stub conservando autorización y ACK.
- Requisitos EARS: TEL-STO-001–008; TEL-NFR-001,002,007.
- Dependencias: TEL-T04-01; TEL-T02-01.
- Archivos afectados previstos: app/telemetry/router.py; tests/test_telemetry.py; tests/test_telemetry_storage.py.
- Criterios de aceptación: Envelope independiente crudo; validación parcial; 403 global seguridad; ACK 200 received sólo después de procesamiento/commit; 503 seguro.
- Tests: TEST-001–005,012–014.
- Evidencia esperada: Resultados HTTP/contadores internos/SQL; tests previos ajustados sólo donde cambió semántica.
- Estado inicial: **NOT_STARTED**.

## TEL-T06-01 — Pruebas unitarias y de privacidad/errores

- Objetivo: Pruebas unitarias y de privacidad/errores.
- Requisitos EARS: TEL-STO-001–010; TEL-NFR-001–005,007.
- Dependencias: TEL-T04-02; TEL-T05-01.
- Archivos afectados previstos: tests/test_telemetry_storage{,_mapping,_repository}.py.
- Criterios de aceptación: Todos los escenarios unitarios del plan con fixtures sintéticos y cobertura por requisito; sin mocks que sustituyan prueba real.
- Tests: TEST-001–008,012–016.
- Evidencia esperada: Resultados exactos, sin secrets en logs ni falsa prueba de commit.
- Estado inicial: **NOT_STARTED**.

## TEL-T07-01 — Integración PostgreSQL real aislada

- Objetivo: Integración PostgreSQL real aislada.
- Requisitos EARS: TEL-STO-004,007,009,010; TEL-NFR-004.
- Dependencias: TEL-T06-01; entorno aislado autorizado.
- Archivos afectados previstos: tests/test_telemetry_storage_integration.py; evidence.md.
- Criterios de aceptación: Fresh/upgrade/idempotentupgrade/defaults/JSONB/GIN/B-tree/CHECK/bulk/rollback y pool real; sin datos compartidos.
- Tests: TEST-001–009,014,016.
- Evidencia esperada: Identidad DB temporal redacted, revisiones y catálogos/filas; pruebas sin skips.
- Estado inicial: **NOT_STARTED**.

## TEL-T07-02 — Verificar permisos e inmutabilidad operativa

- Objetivo: Verificar permisos e inmutabilidad operativa.
- Requisitos EARS: TEL-STO-009; TEL-NFR-001,006.
- Dependencias: TEL-T07-01.
- Archivos afectados previstos: Sólo consultas de privilegios y documentación; cambios GRANT/REVOKE fuera sin autorización.
- Criterios de aceptación: No rutas update/delete; registrar runtime/migrator/owner y privilegios; no afirmar append-only DB si owner lo impide.
- Tests: TEST-007.
- Evidencia esperada: Consulta efectiva de permisos; gate de seguridad si falta control requerido.
- Estado inicial: **NOT_STARTED**.

## TEL-T08-01 — End-to-end con frontend y operaciones reales sintéticas

- Objetivo: End-to-end con frontend y operaciones reales sintéticas.
- Requisitos EARS: TEL-STO-004,008,010; TEL-NFR-005.
- Dependencias: TEL-T07-01; TEL-T07-02; activación local sintética autorizada.
- Archivos afectados previstos: Harness temporal; evidence.md, sin frontend/config productiva.
- Criterios de aceptación: UI/API existentes in/out confirmados y navigation/timing; filas correctas por canales; sin HAR/tokens/negocio real.
- Tests: TEST-010,012,015.
- Evidencia esperada: Chrome/HTTP y consultas DB de 3 eventos mínimos; autoridad servidor preservada.
- Estado inicial: **NOT_STARTED**.

## TEL-T09-01 — Regresión y compatibilidad integral

- Objetivo: Regresión y compatibilidad integral.
- Requisitos EARS: TEL-STO-008,009; TEL-NFR-001,005.
- Dependencias: TEL-T08-01.
- Archivos afectados previstos: Tests existentes sin cambiar producto fuera de alcance; evidence.md.
- Criterios de aceptación: Backend completo en DB separada; Node/Next checks existentes; no skips obligatorios; hash frontend/schema/contract intacto.
- Tests: TEST-011,012,013.
- Evidencia esperada: Comandos exit 0, resumen reproducible y diff final.
- Estado inicial: **NOT_STARTED**.

## TEL-T10-01 — Actualizar guías/evidencias y revisión de entrega

- Objetivo: Actualizar guías/evidencias y revisión de entrega.
- Requisitos EARS: TEL-GIT-001–006; TEL-STO-001–010; TEL-NFR-001–007.
- Dependencias: TEL-T09-01.
- Archivos afectados previstos: services/central-api/README.md y README.es.md; expediente SDD.
- Criterios de aceptación: Documentar comportamiento real y diferencias académicas; criterios verificados y review PASS o bloqueo explícito.
- Tests: DOC-001; validate-delivery; todos los tests aplicables.
- Evidencia esperada: Matriz final IMPLEMENTED/TESTED/VERIFIED, riesgos, diff y reporte.
- Estado inicial: **NOT_STARTED**.

## TEL-T10-02 — Preparar borrador PR/MR hacia main

- Objetivo: Preparar borrador PR/MR hacia main.
- Requisitos EARS: TEL-GIT-001,005,006.
- Dependencias: TEL-T10-01 PASS; aprobación commit/publicación por separado.
- Archivos afectados previstos: PR draft documental; sin rama remota aún.
- Criterios de aceptación: Borrador concreto con problema/cambio/pruebas/limitaciones; no crear/publicar sin autorización; merge sólo humano.
- Tests: TEST-GIT-004; revisión de descripción.
- Evidencia esperada: Borrador revisable final y lista de permisos pendientes; no simular PR.
- Estado inicial: **NOT_STARTED**.

## Gates y progresión

T00 discovery → T01 contrato/gates → T02 mapping → T03 migración → T04 persistencia/sinks → T05 HTTP → T06 unitarias → T07 PostgreSQL → T08 E2E → T09 regresión → T10 entrega. Primer trabajo de código tras autorización: TEL-T02-01.

Si falta integración en main, T00-02 es BLOCKED y no se hacen merges. Si aparecen cambios locales/divergencias, preservar y documentar antes de switch/pull; nunca stash/reset automático ni recreación de rama. Si ya existe rama, auditar su origen/divergencia/status antes de reutilizar. Ninguno de esos casos se observó en este preflight.

Tests Git son comprobaciones no destructivas de status/ref/historial/contenido y revisión de los guards condicionales; no se fabrican cambios locales ni ramas conflictivas para demostrar escenarios que no ocurrieron. Las pruebas funcionales TEST-001–016 son futuras, salvo las comprobaciones baseline relacionadas de T00-04. El SDD completo sigue pendiente de autorización; no crear commits automáticamente.

## Estado de entrega tras autorización e implementación

Autorización: «pues dale», en respuesta a la solicitud concreta de implementar SDD local sintético con tabla/migración y sinks, manteniendo frontend/modelos. Los estados iniciales anteriores se conservan como historia; esta tabla refleja la ejecución actual antes de revisión final.

| Tarea | Estado actual | Evidencia |
|---|---|---|
| TEL-T00-01–04 | VERIFIED | Baseline y rama preservados; preflight revalidado, sólo SDD previo |
| TEL-T00-05 | VERIFIED | SDD completo/ADRs/matriz, revisión documental anterior PASS |
| TEL-T01-01 | VERIFIED | Autorización explícita SDD en esta sesión |
| TEL-T02-01 | IMPLEMENTED / TESTED / VERIFIED | validation.py,mapping.py;39 proyecciones y pruebas de límites/privacidad |
| TEL-T03-01 | IMPLEMENTED / TESTED / VERIFIED | Model/migración0014;fresh/upgrade/roundtrip vacío/catálogos SQL |
| TEL-T04-01 | IMPLEMENTED / TESTED / VERIFIED | Un SQL por lote;pool/commit/rollback reales |
| TEL-T04-02 | IMPLEMENTED / TESTED / VERIFIED | Sinks existentes conectados y E2E in/out; fallos de negocio independientes |
| TEL-T05-01 | IMPLEMENTED / TESTED / VERIFIED | HTTP parcial,seguridad atómica y ACK original;503 sin falso éxito |
| TEL-T06-01 | TESTED / VERIFIED | Pruebas unitarias/mapping/repositorio incluidas en849 backend |
| TEL-T07-01 | TESTED / VERIFIED | PostgreSQL 16 real,90 enfocadas y849 generales solapadas |
| TEL-T07-02 | VERIFIED_FOR_QA | Sin rutas mutables;rol QA INSERT-only funciona/deniega UPDATE DELETE; no promoción de roles compartidos |
| TEL-T08-01 | VERIFIED_FOR_EXISTING_SURFACES | Inventario Next in/out y técnico legacy en Chrome;DB independiente confirma4 eventos; origen interno Next general queda documentado |
| TEL-T09-01 | TESTED / VERIFIED |849 backend sin skips,75Node,73Next,types:check/typecheck y140 hashes intactos |
| TEL-T10-01 | VALIDATED / READY_FOR_FINAL_REVIEW | Guías bilingües/evidencias/aceptación completas; informe final read-only después de este registro |
| TEL-T10-02 | PREPARED_NOT_PUBLISHED | pr-draft.md revisable hacia main; sin commit,push ni PR remoto |

No dedup ni retención real aprobadas. La revisión del almacenamiento no habilita la captura general Next con su config de origen interno, ni autoriza cambios frontend/infra o uso personal/productivo.

## TEL-T11-01 — Activación local posteriormente autorizada

- Objetivo: Aplicar0014 y actualizar sólo el backend del stack habitual de desarrollo sintético.
- Requisitos EARS: TEL-GIT-001,005,006; TEL-STO-004–008,010; TEL-NFR-001,004,007.
- Dependencias: SDD implementado/tests/revisión PASS; autorización «continua» a la pregunta concreta sobre base existente/backend local.
- Archivos afectados previstos: Sólo evidencias/QA/guías; imagen/backend runtime y nueva tabla, sin modificar Compose,.env,frontend ni datos de negocio.
- Criterios de aceptación: Entorno development y fixtures sintéticos,backup privado verificable,0013→0014,3índices,backend healthy,HTTP200/SQL5válidos y2rechazados,tablas de negocio/volumen/otros contenedores preservados.
- Tests: Smoke local de lote mixto,envelope422,auth401,health/status/web/backoffice200; comparación de conteos y contenedores; no suite destructiva sobre la base existente.
- Evidencia esperada: local-activation.md/json,hash/manifest del backup privado e imagen de recuperación retenida.
- Estado inicial: **VERIFIED_FOR_LOCAL_SYNTHETIC_SCOPE**. No autorización de uso real,commit,push o PR.


## Cierre documental posterior a la auditoría — 2026-12-15

Autorización: «continua» después de recomendar ACKreceived,documentación ymaterial revisable antesdepublicar. No modifica estados históricos ni autoriza código/PRremoto.

| Tarea existente | Criterio adicional explícito | Evidencia actual / estado |
| --- | --- | --- |
| TEL-T01-01 | Ratificación actual separada deaprobaciónhistórica | delivery-reconciliation-2026-12-15.md; registradoactualmente,procedenciahistóricanorecuperada |
| TEL-T10-01 / DOC-001 / AC-STO-11 | Sección mapping en docs/telemetry/telemetry-plan.md ytrazabilidad deniveles/fuentes | Secciónaditiva;SDD/ADR/matriz; revisiónfinaldocumental |
| TEL-T10-02 | Título feat: telemetry event storage,body/capturas/E2E/JSONHTTPreal yconfirmación frontendhistórico | pr-update-proposal-2026-12-15.md ydelivery-evidence-2026-12-15.json; PREPARED_NOT_PUBLISHED paraestaactualización |

El PRhistórico#2síestáfusionado; PREPARED_NOT_PUBLISHED de latabla anterior describía su borrador previo. La propuesta actual no se ha publicado. Los cambios Next actuales son posteriores yautorizados, no cambios del ejerciciohistórico. R-06opcionalnoejecutado. [Cierre](delivery-review-2026-12-15.md).


## Incremento HTTP de tres contadores autorizado

TEL-T05-01 yTEL-T06-01 se amplían explícitamente para elmodeloHTTP/ACKtrescampos yclientecompatible; TEL-T07-01/T08-01/T09-01 exigenSQL/E2E/regresiónactuales; TEL-T10-01 actualizaOpenAPI/tipos/documentación. Se mantienenIDs yrecibosinternos. [Plan yaceptación](http-receipt/plan.md). No se reetiquetan pruebas anteriores como nuevas ni se autoriza publicaciónfuncional automáticamente.
