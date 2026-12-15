# Auditoría de conformidad y reconciliación SDD

Fecha: 2026-12-15, Europe/Madrid. Tarea: TELEMETRY EVENT STORAGE — SDD COMPLIANCE & RECONCILIATION AUDIT. Auditoría documental y de solo lectura; no remediación. Rama: `audit/telemetry-storage-sdd-compliance`, creada desde `3208eaaaad5c9708436ba554fe6f1502b9f2992d`, conservando el trabajo local preexistente.

## Resultados independientes

| Evaluación | Resultado | Razón |
| --- | --- | --- |
| A. Cumplimiento literal del ejercicio | **FAIL** | El body no contiene stored/rejected; no se usa literalmente model_validate; falta el mapeo en telemetry-plan.md y el título/material del PR no coincide completamente. PostgreSQL está autorizado por el propietario, pero no es uso literal de Supabase ni aprobación del evaluador. |
| B. Cumplimiento del SDD aprobado | **INSUFFICIENT_EVIDENCE** | El código satisface el contrato adaptado documentado. No hay evidencia independiente suficiente para reconstruir la aprobación y versión del SDD antes de implementar ADR-002. No se ha probado una infracción funcional del SDD adaptado. |
| C. Preparación de entrega | **NOT_READY** | Deben reconciliarse la aceptación de desviaciones, la trazabilidad documental y el material del PR. No hace falta reconstruir el almacenamiento. |

La anterior conclusión que atribuía los cambios frontend al ejercicio histórico era demasiado amplia. Las comparaciones correctas muestran cero cambios frontend del ejercicio. La ausencia de Supabase deja de ser un incumplimiento del SDD adaptado por decisión vinculante del propietario en esta solicitud.

## Fuentes y alcance verificable

Se leyeron en orden CONTEXT.md, AGENTS.md y los tres documentos obligatorios del Memory Bank; también sus índices, conventions.md, Rules 01/07/09 siempre activas y 02/03/05/08 según alcance, README raíz/docs/services, skill validate-delivery y expediente de almacenamiento. La estructura efectiva usa services/central-api, uis/backoffice y uis/website; las afirmaciones históricas que indican ausencia de apps no describen este checkout.

Enunciado funcional: respuesta textual íntegra del propietario en esta conversación, anterior a esta auditoría. Adjunto original disponible: Fase 0, en `/Users/arkaitz.bregel/.codex/attachments/ea3e0fc7-4a42-43f4-9478-61c13dae3774/Pasted text.txt`; no contiene el prompt completo de generación del SDD histórico. Adjunto vigente: `/Users/arkaitz.bregel/.codex/attachments/3ac30369-b78c-4c52-834f-da7b3f24bde7/Pasted text.txt`. No se inventa un archivo del enunciado en el repositorio.

Rutas adaptadas: spec.md, plan.md, tasks.md, traceability-matrix.md, adrs.md, discovery.md, mapping-allowlist.md. No hay specs.md/traceability.md/decisions.md/test-plan.md independientes dentro del expediente: sus funciones corresponden a esos archivos y a D07 de plan.md. Se inspeccionaron implementation-status.md, evidence.md, pr-draft.md, local-activation.json, ambos JUnit, revalidation-report/results, next-origin-fix/report/results, next-activation/report/results, QA/README, docs/telemetry/telemetry-plan.md y event-schemas.json; código storage/mapper/router/validación/modelo/migración, frontend ACK/runtime/config y pruebas storage/Node/Next. Los artefactos nuevos de otras fases siguen siendo trabajo preexistente, no cambios de esta auditoría.

## Historia Git y aprobaciones

| Referencia | SHA / fecha comprobada |
| --- | --- |
| Baseline del ejercicio original | `5b7f17b90b9437cb40fa9ac2a5d1cc8f087952d1` |
| Esquema/repositorio | `18930e948bd51828cd45606e62cdac36305dcab4`, 2026-12-14 11:41:24 +01:00 |
| HTTP/sinks | `c6c3e37f40b25e8c73b1e1d49ffd380e45c55758`, 2026-12-14 11:42:38 +01:00 |
| Tests/QA | `43aa72ce722d9bdb5d7f96caa2bb783a37785672`, 2026-12-14 11:42:38 +01:00 |
| Tip histórico | `42b73444711f6728a19df8a3ef9469aa3df196a6`, 2026-12-14 11:42:53 +01:00; feature/telemetryEventStorage |
| Integración / base actual | `3208eaaaad5c9708436ba554fe6f1502b9f2992d`, PR #2 |

El PR #2 fue consultado directamente con gh: [PR histórico](https://github.com/4GeeksAcademy/mrzarkas-4geeks-aiengineering-devs/pull/2), creado 2026-12-14 11:49:07 y fusionado 11:49:25 Europe/Madrid, base main, rama feature/telemetryEventStorage, cuatro commits anteriores. Título real: `Persist telemetry events in PostgreSQL`.

Los documentos declaran diseño/aprobaciones del 2026-12-09, pero Git incorpora spec.md y adrs.md por primera vez en el commit documental posterior al código del 2026-12-14. Esto no prueba que se diseñara después: demuestra que Git no conserva la versión preimplementación. Tampoco permite fechar independientemente la aprobación citada. ADR-002 atribuye al desarrollador la selección «Conservar frontend/modelos; revisar TEL-STO-002 y TEL-STO-005 para usar TypeAdapter y ACK received (recomendado)». Discovery y PR corroboran documentalmente la decisión, no constituyen acta independiente del propietario/evaluador. No se inventa hora ni aprobador nominal histórico.

Aprobaciones directamente disponibles: sustitución PostgreSQL en la solicitud vigente; la propia instrucción de auditoría permite clasificar TypeAdapter como adaptación aprobada si es equivalente. En esta conversación consta «autorizo» para el parche Next concreto y «ejecuta 1 y 2» para preparación/activación posterior; los informes del 15 de diciembre lo vinculan a ocho rutas. La aprobación PostgreSQL no ratifica automáticamente el ACK ni la entrega académica.

## AUD-001 — PostgreSQL

**APPROVED_ARCHITECTURAL_DEVIATION**. ADR-001, D01 y la decisión vinculante actual respaldan el proveedor. ORM/migración y consulta READ ONLY confirman ocho columnas, UUID con gen_random_uuid, TIMESTAMPTZ, TEXT, NUMERIC nullable, JSONB/default, tres índices solicitados más PK. Pruebas reales verifican JSONB, visibilidad tras commit, rollback y una sentencia VALUES multirow.

La inmutabilidad de TEL-STO-009 es de aplicación: no rutas UPDATE/DELETE. El propietario DB puede UPDATE/DELETE (consulta actual: true/true). El test de rol QA INSERT-only no acredita permisos del runtime habitual. No hay obligación en el SDD de afirmar enforcement DB productivo; no es fallo funcional oculto. No se instalará Supabase ni se cambiarán roles durante la auditoría.

## AUD-002 — TypeAdapter

**APPROVED_TECHNICAL_ADAPTATION** según la condición expresamente indicada en la solicitud. schemas.py define `TelemetryEvent = Annotated[Union[tuple(EVENT_MODELS.values())], Field(discriminator='event_type')]`: no ofrece método model_validate. validation.py reutiliza TypeAdapter y valida cada raw; EventIngress usa list[Any]. Los modelos y los tres contratos están intactos respecto al baseline histórico.

TEL-STO-002, ADR-002, TEL-T02-01 y TEST-002/003/006/012 respaldan la adaptación. Se mantienen discriminador, versión, extras prohibidos, tipos y fechas; se añade límite del raw, sin sanitización que convierta entradas inválidas en válidas. Hay pruebas parciales unitarias y PostgreSQL para 5/0, 3/2 y 0/4. La forma literal model_validate sigue sin cumplirse, por incompatibilidad del enunciado con el modelo real. El historial independiente de aprobación permanece como EVIDENCE_GAP, separado de la equivalencia técnica actual.

## AUD-003 — ACK y contadores

TEL-STO-005 vigente exige exactamente HTTP 200 `{received:N}`, invariante interno N=M+R y stored confirmado tras commit. AC-STO-03 exige ACK 5/5/4, filas 5/3/0 y resultados internos 5/5/0, 5/3/2, 4/0/4. Esa formulación ya existe en el tip histórico; el diff actual del SDD no la introdujo. No se conserva en Git la formulación preadaptación: sólo su descripción retrospectiva en spec y ADR-002.

ADR-002 documenta autorización del desarrollador, sin acta externa ni versión preimplementación fechada. TEL-T04-01 y TEL-T05-01 implementan resultado/endpoint; commits 18930e9 y c6c3e37. Tests `test_http_partial_batches_keep_exact_ack_and_store_only_valid_rows`, `test_internal_result_counts_after_persistence`, `test_http_actual_rows_partial_validation_and_single_bulk` y `test_real_internal_counts_decimal_mapping_and_duplicate_policy` verifican el contrato adaptado. No prueban una respuesta HTTP de tres claves.

Verificación directa frontend: telemetry-service.js, líneas 49–54, exige status 200, JSON parseable, una sola clave, entero received igual a tamaño del lote. Campos adicionales hacen fallar el ACK; hasta tres reintentos adicionales para lotes normales y posterior descarte. El mismo eventId puede insertarse varias veces: no hay dedup. Los tests Node cubren ACK incorrecto, retries y compatibilidad; no se encontró una prueba dedicada que envíe exactamente los tres contadores correctos al cliente. Se clasifica esta ausencia como TEST_COVERAGE_GAP, no prueba de fallo del contrato actual.

StorageResult calcula los tres contadores; router y storage_sink registran conteos seguros después de persistir. Son observables en logs y pruebas, y stored se comprueba con SQL por eventId. No existe endpoint de consulta ni headers públicos de contadores. received no permite inferir stored a un cliente manual. El smoke histórico real de local-activation.json registra HTTP 200 `{received:7}`, cinco filas válidas y dos rechazadas; no es un body HTTP de tres claves.

Errores: session.begin hace commit al salir; store_batch construye resultado después. Error de conexión/execute/commit produce StorageUnavailable y HTTP503 saneado/no-store, rollback cuando hay transacción. Tests incluyen error PostgreSQL real y cancelación. Cancelación/respuesta perdida puede dejar resultado incierto y duplicación en retry; no se afirma exactly-once.

| Alternativa evaluada, no implementada | Frontend | SDD vigente | Enunciado literal | Cambios/riesgos/aprobación |
| --- | --- | --- | --- | --- |
| Conservar ACK received | Compatible | Coincide | No cumple tres claves | Sin cambio de código; ratificar evidencia de ADR-002 y aceptación académica. No expone M/R al cliente. |
| Tres contadores en body | Incompatible con cliente actual | Contradice TEL-STO-005/008 | Cumple esa cláusula | Cambiar modelo respuesta, router, cliente, tests/docs; aprobación explícita de contrato/frontend y revisión SDD. Contradice cero cambios frontend y puede duplicar filas si se cambia sólo backend. |
| ACK actual + headers de contadores | Compatible con comprobación JSON | Extensión aún no aprobada | No cumple body exigido | Añadir headers/documentación/tests; CORS expose si cliente los lee. Requiere aprobación de contrato y revisión de alcance; no revela payload. |
| ACK actual + logs/SQL | Compatible; ya existe | Coincide | No sustituye JSON literal | Preparar evidencia real; no afirmar que SQL reconstruye rejected por sí solo. Ratificación/aceptación de desviación para entrega. |
| Ruta administrativa/versionada separada | Cliente original conservado | Fuera del alcance actual | No cumple por sí sola POST requerido | Nueva API, auth/observabilidad/tests/docs; aprobación específica. Mayor superficie para una necesidad limitada. |

No se recomienda elegir silenciosamente una alternativa. El enunciado afirma que el cliente ignora el body y el código demuestra lo contrario: **SPECIFICATION_INCONSISTENCY**. La modificación literal incompatible no es una reparación mínima autorizada.

## AUD-004 — Frontend y baselines

Comparaciones realizadas: `git diff --name-status 5b7f17b 42b7344 -- uis` vacío; `git diff --name-status 42b7344 HEAD -- uis` vacío; `git rev-list --left-right --count main...feature/telemetryEventStorage` = 1/0, porque main contiene el merge; cuatro commits exclusivos de la rama respecto a 5b7f17b, ninguno cambia uis. Por tanto **COMPLIANT** para cero frontend del ejercicio histórico y **BASELINE_COMPARISON_ERROR** para atribuir el working tree actual a esa entrega.

Los cambios posteriores del 2026-12-15 son **UNRELATED_SUBSEQUENT_CHANGE** respecto al almacenamiento histórico, aunque están registrados en el expediente de su revalidación. Rama original de trabajo feature/telemetry-event-storage, sin commits nuevos; no se puede asignar un SHA a cambios sin commit. Motivación AUD-01/NEXT-AC-01–07; TEL-R08–10 y ACT-01–06/TEL-R11–12. No eran necesarios para persistir HTTP/sinks ni para el E2E técnico legacy del ejercicio; corrigen captura general Next en la topología proxy. Autorización «autorizo» y posterior «ejecuta 1 y 2» disponibles; spec.md añade una excepción explícita del incremento.

Ocho rutas del incremento, todas sin commit: uis/backoffice/src/app/telemetry/config.json/route.ts; operational-incidents/telemetry/runtime.js; operational-incidents/telemetry/tests/runtime.test.mjs; tests/telemetry-config.test.ts; README.md y README.es.md de uis/backoffice y de operational-incidents/telemetry. Sólo dos alteran comportamiento: endpoint relativo exacto y resolución al origen navegador. TelemetryService no se modifica. No se atribuyen a otro proyecto posterior inexistente ni se revierte el parche.

## AUD-005 — telemetry-plan.md

**DOCUMENTATION_GAP** en el enunciado original: exige documentar mapping en docs/telemetry/telemetry-plan.md. No tiene sección telemetry_events ni contrato persistente actual; sí historia 1.1/1.2 y roadmap. Información equivalente existe en spec.md, mapping-allowlist.md y ADR-005, incluido value fuera de tags; por tanto no falta el diseño técnico.

TEL-STO-010 cubre dimensiones, no exige esa ruta documental. TEL-T10-01 enumera README API y expediente SDD, no telemetry-plan.md; su cierre se apoyó en esas guías/matriz/review. No se encontró tarea específica marcada completa para la ruta omitida. El defecto es de trazabilidad original→plan→DoD, no una tarea ficticia incumplida. El literal tags=properties y la exclusión deliberada de timing.value requieren documentar la proyección; no se pierde el número, se almacena en columna value.

Corrección mínima propuesta, sin ejecutar: añadir al final de telemetry-plan.md una sección «Almacenamiento PostgreSQL — contrato 1.3.0», con tabla envelope→DB (UTC/service/event_type/info/value/message/tags), allowlist por referencia a mapping-allowlist.md, eventId/schemaVersion, exclusión user/session y requestId sólo interno, value separado, validación parcial, una sentencia/commit/rollback503, ACK real y desviación respecto al body original. Mantener intacta la cronología y enlazar ADRs/evidencia. Actualizar TEL-T10-01/DOC-001 y matriz con la ruta explícita, conservando IDs y aprobación de toda modificación posterior.

## AUD-006 — Entrega y PR

El PR histórico sí corresponde al ejercicio y fue fusionado. Su descripción confirma bulk, rechazo individual, contratos intactos y excepciones; enlaza implementation-status/local-activation. No incluye las capturas ni el JSON solicitado y no usa `feat: telemetry event storage`. pr-draft.md dice «no publicado» porque describe una etapa anterior: no es evidencia del estado remoto actual. **DOCUMENTATION_GAP** para título/material; **EVIDENCE_GAP** para cuerpo HTTP de tres claves, que actualmente no existe.

Se inspeccionaron visualmente evidencias/telemetry_events.png y telemetry_table.png: PostgreSQL/psql, ocho columnas e índices; muestran al menos diez filas técnicas y una fila incident_transitioned de negocio en la primera captura. No muestran entrada/salida de inventario ni JSON HTTP; los resultados E2E separados sí confirman in/out. Hay capturas reales reutilizables bajo la autorización PostgreSQL, no deben llamarse capturas Supabase ni nuevas capturas de esta auditoría. La cifra capturada de filas pertenece al momento de captura, no al estado actual.

Consulta actual READ ONLY: ocho columnas, tres índices más PK, trece tipos presentes, cinco eventIds del smoke mixto histórico encontrados. No hay inbound/outbound en esta base habitual en la consulta agregada actual; su evidencia pertenece a DB E2E aislada y está identificada en revalidation/next-origin-fix. No se generaron nuevas operaciones de negocio. Para entrega, adjuntar evidencia E2E trazable y/o capturar filas reales en el entorno autorizado elegido tras aprobar esa actividad; no fabricar cinco filas ni M/R en el body.

## Integridad del proceso SDD

**Specification integrity.** La incompatibilidad modelo/método y ACK/cliente fue detectada en discovery/ADR-002, no apareció por primera vez en QA. Las dos formulaciones se adaptaron y el SDD avisó que no eran literales. No se encontró eliminación oculta de requisitos funcionales en el diff actual. Falta una matriz explícita enunciado original→desviación→aceptación externa y un snapshot preimplementación. Información histórica y vigente coexiste con estados distintos, dificultando lectura.

**Plan integrity.** D01–D08 y T00–T10 cubren implementación/validación; las evidencias muestran esas capacidades. Los permisos runtime y la captura general Next quedaron limitados explícitamente; no se prueba que se ignoraran gates de producción. No se puede demostrar desde commits la aprobación previa del diseño. El ordine tabla→endpoint→E2E aparece en commits/tareas, no demuestra el instante real de cada ejecución.

**Task integrity.** TEL-T10-01 dejó fuera la ruta documental exacta y T10-02 sólo pedía borrador autorizado, no publicación académica con captura/JSON/título. Las tablas iniciales NOT_STARTED se conservan como historia y una tabla posterior refleja ejecución; no son prueba de tareas abandonadas. T10-02 PREPARED_NOT_PUBLISHED está desactualizado frente al PR remoto; los increments Next sí tienen tareas/autorizaciones diferenciadas. No cerrar tareas documentales por pruebas de código.

**Test coverage integrity.** Ambos JUnit inspeccionados contienen 849 casos, cero failure/error/skipped, con 90 storage incluidos, no adicionales. La revalidación de backend no se repitió durante esta auditoría. Los resultados del parche Next registran 78 Node y 78 Vitest/10 archivos, tipos/build PASS; se corresponden a fases posteriores, no al PR histórico que reportó 75 Node/73 Next. Durante esta auditoría se repitieron las 78 Node (exit0, 185.207541ms). Las 759 pruebas backend no storage son regresión de otros dominios, no 759 nuevos criterios storage. TEST-001–009/011–016 tienen contrapartes en tests; TEST-010 en Chrome/SQL. Documentación, aprobaciones, título/material PR y método literal no quedan acreditados por ese número. No existe test dedicado de tres claves correctas→rechazo frontend ni inyección física de respuesta perdida; el segundo límite ya está declarado. No se identificó prueba de un body con tres claves que se anunciara falsamente como ejecutada. Las pruebas validan el SDD adaptado; la independencia de su aprobación es un problema de evidencia, no prueba de adaptación no autorizada.

**Definition of Done integrity.** implementation-status/revalidation declaran VERIFIED/PASS sólo para alcance local sintético aprobado; AC-STO-01–11 y validate-delivery, con owner/Next/retención limitados. No equivalían a entrega académica literal. AC-STO-11 no obligó a verificar telemetry-plan.md ni material remoto según el texto original; la auditoría posterior inicialmente comparó otro alcance y otro baseline. Existe fallo de trazabilidad/validación de entrega, y falso positivo de atribución frontend. No hay evidencia para responsabilizar a una persona ni afirmar que el SDD no existió antes del código.

## Por qué aparecieron discrepancias al final

Las pruebas y DoD verificaron el SDD adaptado, mientras la revisión final aplicó el enunciado literal. Algunas diferencias ya estaban declaradas y autorizadas documentalmente; faltaba separar esas dos evaluaciones. Los requisitos documentales y de publicación no se tradujeron a criterios verificables de ruta/título/material. Git conservó el SDD junto al cierre, sin snapshot de aprobación previo. Finalmente, comparar el working tree posterior con el ejercicio histórico produjo un falso positivo frontend. El problema principal es trazabilidad entre alcances, versiones y evidencias de aceptación; no una ausencia demostrada de bulk insert o validación parcial.

Matriz completa: [requirements-reconciliation.md](requirements-reconciliation.md). Causas: [root-cause-analysis.md](root-cause-analysis.md). Acciones no ejecutadas: [remediation-plan.md](remediation-plan.md). Controles y readiness: [delivery-readiness.md](delivery-readiness.md).
