# Matriz de trazabilidad — Telemetry Event Storage

Revisión iniciada el2026-12-14 y ejecutada el2026-12-15: **PASS_FOR_LOCAL_SYNTHETIC_SCOPE**,alcance sintético aprobado mediante «adelante». Rama `feature/telemetry-event-storage`; [informe nuevo](revalidation-report-2026-12-15.md),[resultados](revalidation-results-2026-12-15.json),[JUnit849](revalidation-backend-tests-2026-12-15.xml),[plan autorizado](revalidation-plan-2026-12-15.md). La evidencia histórica en implementation-status.md y la auditoría14 permanecen separadas.

## Trazabilidad de la revalidación vigente

| Requisito | Tarea / método | Evidencia actual y pendiente |
| --- | --- | --- |
| TEL-STO-INIT-001–006; TEL-GIT-001–006 | R00/01/07, Git/contexto/hash | G0 y preservación verificados; rama vigente actualizada expresamente |
| TEL-RV-001 | R01/02, scope/autorización | Aprobación expresa «adelante» antes de recursos/migraciones/tests |
| TEL-RV-002 | R02/03/05, guard DB/container | IDs/labels/tmpfs/loopback/sinvolúmenes verificados; DB nuevas |
| TEL-RV-003 | R01/04/06/07, hashes/refs/outputs | Runtime0cambios rastreados; refs intactos,evidencia histórica conservada |
| TEL-RV-004 | R03/04/05/07, resultados por criterio | Backend849/0skip,Next73/tipos,Chrome/SQLindependiente actuales |
| TEL-RV-005 | R02–07, guards y manejo de fallo | No fallos de tests; limpieza sóloIDspropios,ninguna reparación |
| TEL-STO-001/002/003/005/006 | R03, tests HTTP/storage/mapping | Lotes HTTP/SQL reales5/3/0 filas,ACK/counts/envelope/seguridad |
| TEL-STO-004/007 | R03, storage_integration/SQL/pool | Multirow/commit/rollback real y pool verificados |
| TEL-STO-008 | R04/05, assets/ACK/Node/Next | Hashes/modelos/JSON intactos,6assetsidénticos,ACK/E2E yNextQA73 |
| TEL-STO-009 | R03/07, rutas y QA INSERT-only | Sin rutas mutables yrolQAreal probados; runtime compartido fuera de alcance |
| TEL-STO-010 | R03/05, mapping y SQL independiente | Mapping39/39,NUMERIC/JSONB/TZ reales ytagsE2E verificados |
| TEL-NFR-001/002/003/007 | R03/04, auth/limits/tags/logs | Tests/integración actuales; outputs saneados,sin parámetros/credenciales |
| TEL-NFR-004/005 | R03/05, pool/sinks/negocio | Tests completos/pool/sinks y movimientos in/out confirmados por SQL |
| TEL-NFR-006 | R01/07, revisión de scope | Sin purgas ni política nueva; gate de Claire para uso real conservado |

RV-AC-01–06 se verificaron en revisión documental. AC-STO-01–11 tienen ahora matriz de ejecución en el informe nuevo,con límites explícitos para rolQA ysuperficies existentes. AUD-01/captura generalNext no se afirma resuelto;Node75del14 no se suma ni se presenta como reejecutado. El nombre nuevo TEL-GIT-001 deriva de la solicitud de inicialización,sin alterar ramas históricas.

## Trazabilidad del incremento Next — 2026-12-15

Incremento posterior para AUD-01,autorizado mediante «autorizo»: NEXT-AC-01–07 yTEL-R08–10 tienen evidencia propia en [next-origin-fix-2026-12-15.md](next-origin-fix-2026-12-15.md),sin modificar requisitos funcionales backend. Config/origen/headers/ACK/modelos:unitarios yChromeactual;compatibilidad:legacy/inventario/SQL;validación:Node78,Next78/tipos/build;preservación/cleanup:IDs/hashes yrecursosretirados. La correcciónse verifica enQA,noenelstackhabitual que siguecon imagenanterior. Las referencias anteriores aAUD-01fueradealcance se limitan a larevalidación original antes deesta autorización.

Incrementoposterior «ejecuta1y2»: ACT-01–06 yTEL-R11/12 se verifican en [next-activation-2026-12-15.md](next-activation-2026-12-15.md),con [evidenciahabitual](next-activation-results-2026-12-15.json). Buildruntime/probe/dry-run antesdeactivar;Nextimagenreemplazada;API/DB/config yotrosIDsimágenes/montajesconservados;proxyDNSrecargadosinrecrear;Chrome2vistas/2ACK200ySQL4eventos;negocio/0014intactos;recoveryretenidoytemporalesretirados. Esto superalaobservación deimagenhabitualpendiente,sinpromover alcancereal/producción nioperacionesGit.

## Matriz histórica — diseño inicial y entrega del 2026-12-09

La matriz siguiente conserva el diseño inicial y sus evidencias esperadas. Las expresiones «actual/futuro/pendiente» dentro de esta sección describen etapas históricas y se contrastan con la cobertura ejecutada al final. D01–D08 remiten al diseño histórico de plan.md.

| Requisito EARS | Diseño | Task | Test | Evidencia esperada / actual |
|---|---|---|---|---|
| TEL-GIT-001 | Discovery Git; D08 | TEL-T00-01,03; TEL-T10-01 | TEST-GIT-001,004 | Actual: rama objetivo desde baseline; futuro diff final |
| TEL-GIT-002 | Discovery baseline | TEL-T00-02,03,04 | TEST-GIT-002; BASE-HTTP-001 | Actual: ancestros/código/JSON y HTTP 200 |
| TEL-GIT-003 | Guard de baseline | TEL-T00-02 | TEST-GIT-002,003 | Actual: ninguna dependencia pendiente; guard documentado; condición no observada |
| TEL-GIT-004 | Guard de preservación | TEL-T00-01,03 | TEST-GIT-001,003 | Actual: limpio sin cambios previos; guard documentado; conflictos no observados |
| TEL-GIT-005 | Registro baseline | TEL-T00-01–05 | TEST-GIT-001,002,004 | Actual: origen/trabajo/SHA/integración/cambios/dependencias en discovery |
| TEL-GIT-006 | D08 protección main | TEL-T00-03; TEL-T10-01,02 | TEST-GIT-004 | Actual: main/origin SHA idéntico, sólo docs en feature |
| TEL-STO-001 | D02 envelope independiente | TEL-T02-01; TEL-T05-01 | TEST-001–004 | Futuro: entrada raw/mixed/scalars, respuestas y conteos |
| TEL-STO-002 | D02 TypeAdapter; ADR-002 | TEL-T02-01; TEL-T06-01 | TEST-002,003,006,012 | Futuro: union existente intacta y validación individual; formulación literal anterior sustituida |
| TEL-STO-003 | D02/D03 validación parcial | TEL-T02-01; TEL-T04-01; TEL-T05-01 | TEST-002,003 | Futuro: filas 3/0 y conteos 5/3/2,4/0/4 |
| TEL-STO-004 | D03 bulk; D04 sinks | TEL-T04-01,02; TEL-T07-01 | TEST-001,002,008,009 | Futuro: una execute SQL multirow y commit real |
| TEL-STO-005 | D02 ACK; D03 commit; ADR-002 | TEL-T04-01; TEL-T05-01 | TEST-001–005,012 | Futuro: ACK received sólo; contadores internos correctos; formulación literal anterior sustituida |
| TEL-STO-006 | D02/D05 envelope/límites | TEL-T02-01; TEL-T05-01 | TEST-004,013,014 | Futuro: 4xx y ninguna inserción |
| TEL-STO-007 | D03 rollback; D04 aislamiento | TEL-T04-01,02; TEL-T05-01; TEL-T07-01 | TEST-005,009,015 | Futuro: fallo execute/commit 503 y 0 filas sin falso accepted |
| TEL-STO-008 | D02/D08 compatibilidad | TEL-T05-01; TEL-T08-01; TEL-T09-01 | TEST-010–013 | Actual: stub HTTP+75 Node; futuro hashes y E2E persistente |
| TEL-STO-009 | D01/D06 inmutabilidad | TEL-T03-01; TEL-T07-02 | TEST-007,009 | Futuro: rutas/privilegios efectivos/metadata y límites owner |
| TEL-STO-010 | D05 mapping/allowlist | TEL-T02-01; TEL-T03-01 | TEST-006,009,010,014 | Futuro: 39 proyecciones y dimensiones reales de inventario/técnicos |
| TEL-NFR-001 | D02/D05 auth/CORS | TEL-T05-01; TEL-T09-01 | TEST-012,013 | Actual: tests baseline CORS/context; futuro cero insert en denegaciones |
| TEL-NFR-002 | D02/D05 límites | TEL-T02-01; TEL-T05-01 | TEST-004,013,014 | Futuro: 20/48 KiB/2 KiB y casos boundary |
| TEL-NFR-003 | D05 tags | TEL-T02-01; TEL-T06-01 | TEST-006,014 | Futuro: allowlist/tipos/nesting/tamaño y no secretos |
| TEL-NFR-004 | D03/D06 pool/sesión | TEL-T04-01; TEL-T07-01 | TEST-005,008,009 | Futuro: rollback, close/pool y una inserción |
| TEL-NFR-005 | D04 sinks best effort | TEL-T04-02; TEL-T08-01; TEL-T09-01 | TEST-010,011,015 | Futuro: movimiento/auditoría no afectados por fallo telemetría |
| TEL-NFR-006 | D06/D08 retención | TEL-T07-02; TEL-T10-01 | TEST-007; DOC-001 | Actual: ausencia de política aprobada y no purgas; futuro diff/permiso/gate |
| TEL-NFR-007 | D05 errores/logs | TEL-T02-01; TEL-T05-01; TEL-T06-01 | TEST-005,014,015 | Futuro: logs/respuestas saneados sin payload ni SQL values |

## Definición de comprobaciones documentales/Git

- TEST-GIT-001: status, rama activa, staged/unstaged/untracked antes de operar; preservación por inspección, sin fabricar cambios ni reset.
- TEST-GIT-002: fetch, main/origin SHA/divergencia, ancestor y presencia efectiva de componentes/paridad JSON; adecuado también ante squash por contrastar código, no sólo historial.
- TEST-GIT-003: revisar guard TEL-GIT-003/004 en discovery/tasks; no integración/cambios conflictivos en esta ejecución, por lo que no se afirma ejecución de un merge bloqueado ni prueba de conflicto real.
- TEST-GIT-004: HEAD de feature=baseline al crear; main/origin permanecen baseline; diff sólo alcance aprobado y ramas previas intactas.
- BASE-HTTP-001: módulo real TelemetryService en Node→FastAPI loopback con claves efímeras/DB deshabilitada, ACK 2 y colas 0. No sustituye TEST-010/012 sobre persistencia.
- DOC-001: enlaces locales, IDs/cobertura, coherencia de estados y diff/manifest, revisión validate-delivery del alcance documental. No sustituye prueba SQL.

## Cobertura y aceptación académica

Diseño: 6 Git+10 almacenamiento+7 NFR cubiertos; 16 tests funcionales futuros y 4 comprobaciones Git. Ejecutado: preflight,78 Python,75 Node y smoke HTTP baseline. TEST-001–016 del nuevo almacenamiento: NOT_RUN; AC-STO-02–10 todavía no VERIFIED. TEL-STO-002/005 anteriores quedan sustituidos por decisión humana; no se oculta la diferencia académica. Supabase literal sustituido por PostgreSQL según ARCH-001 explícita. Readiness documental READY_WITH_CONDITIONS; completitud funcional NOT_IMPLEMENTED, no PASS del ejercicio entero.

## Cobertura ejecutada vigente

Los 23 requisitos tienen evidencia en la matriz de aceptación de implementation-status.md y en backend-tests.xml (849 casos sin skips). TEST-001–009/011–016 tienen pruebas automatizadas del comportamiento aplicable; TEST-010 tiene Chrome y DB independiente. La pérdida física de respuesta no se inyectó en la red: las pruebas de retries frontend y duplicación DB sustentan el riesgo sin garantía exactly-once. Las dos formulaciones literales002/005 fueron revisadas por el desarrollador; no se afirma cumplimiento literal anterior.


## Reconciliación documental vigente — 2026-12-15

La ratificación actual «continua» permite conservar el SDD adaptado desde ahora; no acredita retrospectivamente una aprobación preimplementación ni la aceptación del evaluador. Véanse [registro](delivery-reconciliation-2026-12-15.md) y [matriz de auditoría histórica](audits/requirements-reconciliation.md).

| Original / EARS | Tarea / criterio | Fuente de cierre actual | Diferencia conservada |
| --- | --- | --- | --- |
| Proveedor / D01 / ADR-001 | TEL-T10-01 | PostgreSQLautorizado yconsultaSQL | SustituciónSupabase, noaprobaciónevaluador |
| Método / TEL-STO-002 | TEL-T01-01 / TEST-002/006/012 | TypeAdapterequivalente,ratificaciónactual | model_validateliteralnoutilizado;historialprevioincompleto |
| Body / TEL-STO-005/008 | TEL-T01-01 / AC-STO-03 | ACKreceived; M/Rinternos;paquetemixto | Body3nocumplido;SQL/logsnoHTTP |
| Mapping / TEL-STO-010 | TEL-T10-01 / DOC-001 / AC-STO-11 | docs/telemetry/telemetry-plan.md,secciónPostgreSQL1.3.0 | timing.valueencolumna,sinduplicaciónentags |
| Entrega / AC-STO-11 | TEL-T10-02 | propuestatítulo/body,capturasreales,E2E yfuentes | Propuestalocal,noediciónPRremota |
| Frontend / TEL-STO-008 | TEST-012 / Gitdiff | baseline5b7f17b→tip42b7344vacíoenuis | IncrementoNextposteriorseparado |

Losresultadoshistóricosnofueronreescritos. Documentaciónlocalpreparada,publicaciónyaceptaciónexternapendientes. [Revisiónactual](delivery-review-2026-12-15.md).


## Incremento HTTP vigente de tres contadores

| EARS / aceptación | Implementación / prueba requerida |
| --- | --- |
| TEL-STO-005 / AC-STO-03 | TelemetryStorageReceipt yrouter; HTTP5/5/0,5/3/2,4/0/4 ySQLfilas5/3/0; commitantesdeACK |
| TEL-STO-008 / AC-STO-08 | Clientecompatible conlegacy/3campos; Nodevalid/invariant/negative/missing/extra/rollout ysinretrydelmixto |
| TEL-STO-002 | TypeAdapteroriginal ymodeloTelemetryEventintacto |
| TEL-STO-004/007 / AC-STO-05 | UnSQLporlote y503/rollback; sinks/recibosinternosintactos |
| AC-STO-11 / TEL-T10-01 | OpenAPIrespuestaúnica ytiposgenerados;READMEbilingües; evidencia nueva separada |

Propietario aprobó laexcepciónfrontend ycontratotrescampos después deaprobar1/2. [Plan](http-receipt/plan.md); losresultadosanterioresdeACKreceived sonhistoria. No se afirmaaceptaciónformalexterna ni commits/PRfuncionales realizados.
