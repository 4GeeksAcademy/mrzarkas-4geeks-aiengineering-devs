# Plan de implementación — Telemetry Event Storage

Revisión iniciada el2026-12-14 y ejecutada el2026-12-15: **revalidación del módulo integrado**, sin implementación nueva. Rama `feature/telemetry-event-storage`,baseline `3208eaaaad5c9708436ba554fe6f1502b9f2992d`. Estado: **PASS_FOR_LOCAL_SYNTHETIC_SCOPE** para alcance sintético aprobado mediante «adelante». [Plan autorizado](revalidation-plan-2026-12-15.md),[informe nuevo](revalidation-report-2026-12-15.md),[resultados](revalidation-results-2026-12-15.json). Hallazgos: [auditoría](functional-audit-2026-12-14.md). Requisitos: [spec](spec.md). Tareas actuales e historia: [tasks](tasks.md).

Las secciones D01–D08 conservan el diseño de la implementación histórica autorizada del 2026-12-09 y sus decisiones; resultado ejecutado en [implementation-status.md](implementation-status.md). No autorizan crear otra tabla, migración, servicio o frontend en la ejecución actual. Baseline y gates: [discovery](discovery.md); [ADRs](adrs.md) sin nuevas decisiones de producto.

## Arquitectura actual y propuesta

Actual verificado en código: TelemetryService → HTTP ingress autenticado → EventIngress crudo → TypeAdapter/controles de admisión → mapping → store_batch → un INSERT/commit PostgreSQL → ACK received. Productores internos → ServerQueue/stub_sink o diagnostic_sink → receive_internal → el mismo almacenamiento. Existe telemetry_events en modelo/migración0014. La arquitectura anterior sin persistencia pertenece al baseline histórico, no al checkout actual.

Arquitectura implementada que se propone revalidar, sin nuevas aplicaciones, transportes ni workers:

```mermaid
flowchart TD
  F[TelemetryService intacto] --> H[POST /telemetry/events existente]
  H --> A[Envelope y autorización existentes]
  A --> V[Validación individual TypeAdapter]
  P[Productores internos existentes] --> Q[ServerQueue y canal diagnóstico existentes]
  Q --> S[Adaptadores de sinks internos confiables]
  S --> V
  V --> M[Mapping y allowlist]
  M --> T[Servicio: resultado y transacción del lote]
  T --> R[Repositorio: un bulk insert]
  R --> D[(PostgreSQL telemetry_events)]
  T --> C[Commit confirmado y contadores internos]
  C --> H
```

HTTP y sinks comparten validación/mapping/repositorio, pero no un bypass de autenticación: sólo HTTP recibe credencial externa y valida contexto/actor; los sinks reciben exclusivamente lo producido por canales internos con allowlists distintas. No exponer bandera trusted en request ni aceptar server-only desde navegador. Validación precede a escritura. Una sesión DB propia evita compartir la transacción del movimiento que ya hizo commit.

## Componentes y archivos previstos

Rutas relativas a `services/central-api/`, salvo indicación. Son responsabilidades del diseño; se crearon los archivos de producto indicados. Las pruebas de repositorio se agrupan en test_telemetry_storage.py:

| Responsabilidad | Archivo |
|---|---|
| Envelope crudo HTTP y resultado interno | `app/telemetry/storage_schemas.py` |
| Adaptador TypeAdapter reusable | `app/telemetry/validation.py` |
| Mapping/allowlist 1.3.0 | `app/telemetry/mapping.py` |
| SQLAlchemy tabla | `app/telemetry/models.py` |
| Registro de metadata | `app/db/models/__init__.py` (mínima importación, protegido) |
| Repositorio bulk | `app/telemetry/repository.py` |
| Orquestación/transacción | `app/telemetry/storage.py` |
| Adaptación de sinks confiables | `app/telemetry/storage_sink.py` |
| Sustitución HTTP stub | `app/telemetry/router.py` |
| Wiring sinks existentes | `app/telemetry/server.py`, `diagnostic_producer.py` (sólo sink, sin captura/cola) |
| Migración nueva | `alembic/versions/0014_telemetry_events.py` (reconfirmar número/head) |
| Pruebas | `tests/test_telemetry_storage{,_mapping,_repository,_integration}.py`, ajustes acotados en `tests/test_telemetry.py` |
| Guías finales | `README.md`, `README.es.md`; expediente en `docs/specs/telemetry-event-storage/` |

Mantener juntos tipos/funciones si dos archivos no aportan separación útil; la tabla expresa responsabilidades, no exige un framework de capas. No modificar `schemas.py`, JSON contracts, fuentes ADK, frontend, configuración endpoint ni tests frontend. No instalar dependencias. Si falta tooling de integración, usar entorno temporal aprobado y documentarlo; no alterar lockfiles por conveniencia.

## D01 — PostgreSQL frente a Supabase y migración

ARCH-001 aprobada por el prompt: PostgreSQL local reproduce UUID, TIMESTAMPTZ, NUMERIC, JSONB, GIN/B-tree y ACID. Diferencia académica: no uso literal de servicio/SDK Supabase ni sus APIs gestionadas; documentado en ADR-001. El almacenamiento nativo satisface capacidades relacionales del ejercicio, no equivale a todos los productos Supabase.

Definir ORM con Base existente y tabla/índices de spec; incluir import en metadata Alembic. Revisar head único con `alembic heads` antes de nueva revisión; si avanzó main, documentar divergencia, sin merge automático. Crear upgrade aditivo, sin backfill de logs ni tablas de negocio. DDL transaccional normal para tabla vacía; no índices concurrentes por defecto. Default gen_random_uuid en servidor, no eventId como PK. El downgrade elimina únicamente la tabla nueva, pero sólo se prueba/autoriza en DB desechable. No ejecutarlo sobre datos existentes.

Integración obligatoria: DB PostgreSQL 16 fresh aplica 0001→head; otra DB fresh queda0013 y sube a0014; verificar constraints/defaults/tipos y tres índices por catálogo PostgreSQL. Segunda ejecución upgrade head sin efectos adicionales. Roundtrip downgrade/upgrade exclusivamente desechable con autorización expresa de destrucción del entorno de prueba. No lanzar migraciones en volumen compartido para discovery.

## D02 — Contrato y compatibilidad

El desarrollador autorizó TypeAdapter y ACK received; el diseño no necesita excepción para tocar modelos/frontend. Crear envelope HTTP separado (`events: list[Any]`, strict/extra forbid/min1/max20), no relajar TelemetryBatch existente que usa la cola interna. Resultado interno inmutable/simple con received/stored/rejected e invariante. No ampliar TelemetryReceipt publicado ni introducir headers de conteo sin requisito.

La respuesta HTTP 200 permanece exactamente `{received:N}`. Internamente stored se fija únicamente después del commit y se verifica con conteo real. Un lote totalmente inválido pero con envelope/contexto autorizados retorna received N, stored 0/rejected N internos; no insert. ACK significa recibido/procesado, no fila individual. Las pruebas originales de respuesta tres campos se adaptan al criterio autorizado y no se anuncian como cumplimiento literal previo.

Tests atómicos antiguos de secretos/invalid-date/nan deben cambiar su expectativa a rechazo individual200 para envelope válido; empty/over-count/extra-envelope siguen 422. Context mismatch y productor no autorizado siguen 403 atómico. Preservar nombres/escenarios y explicar expectativas revisadas, sin borrar cobertura. La aserción antigua «no database session allowed» para lote válido deja de aplicar y se sustituye por prueba contra repositorio aislado; no declarar regresión sin distinguir cambio funcional autorizado.

No ampliar OpenAPI de otros endpoints. El esquema de entrada del mismo endpoint describe aceptación individual cruda, sin cambiar estructura enviada. No refrescar snapshots frontend protegidos para este hito; verificar que sus consumidores sólo esperan received y no usan validación del request schema para generarlo. Si un check de snapshot exige cambios, reportar la dependencia y pedir aprobación concreta.

## D03 — Servicio, transacción y bulk insert

1. Validar todos los raw y controles de admisión antes de abrir sesión de escritura; generar rows fuera de transacción.
2. Si rows vacío, retornar resultado sin ejecutar repositorio ni crear sesión para insertar (lecturas de contexto previas pueden existir).
3. Con `async with SessionLocal() as session` y `async with session.begin()`, ejecutar una sola sentencia SQLAlchemy PostgreSQL `insert(TelemetryRow).values(rows)` mediante una llamada execute. Expresión VALUES multi-row, sin bucle SQL ni fallback por fila. No se necesita RETURNING de IDs: commit exitoso confirma len(rows).
4. Salir del context manager confirma commit. Sólo entonces devolver stored=len(rows). Excepción de conexión/execute/commit se propaga al límite de error saneado; transacción rollback si abierta, sesión devuelta al pool.

No usar sesión global de request que haya autobegin por lectura de contexto. El resolve_clinic existente tiene su propio ciclo; la sesión del lote es independiente. Reutilizar engine/pool importados, no crear uno por sink. Sin pool adicional, conexiones por fila, SAVEPOINT por evento ni UPSERT. Tests spies deben observar una única llamada y SQL real; no aceptar sólo un mock de servicio como evidencia de bulk.

## D04 — Sinks internos y aislamiento de negocio

Modificar únicamente cuerpo/wiring de `stub_sink` y `diagnostic_sink`, conservando API callable async y `TelemetryReceipt` para ServerQueue. El adaptador propio entrega al servicio común con allowlist interna (`SERVER_EVENTS` o `DIAGNOSTIC_EVENTS`), sin HTTP loopback nuevo ni credenciales de usuario reutilizadas para escritura. Conservar timeout 1 s, batching20/10, scopes, triggers, queue counters y fallo best effort.

Los eventos de negocio se emiten tras commit existente. Un fallo del sink nunca revierte una entrada/salida ni su auditoría. El adaptador no confirma received hasta que terminó el lote; si DB falla lanza error para que ServerQueue cuente discarded, no accepted. Diagnóstico de error de persistencia se limita a logging seguro o contador local independiente; nunca genera recursión en el sink diagnóstico roto. Las colas actuales no son outbox durable.

Sinks y mapping no crean fuentes para los ocho tipos pendientes del catálogo. La tabla puede soportar sus dimensiones contractuales, pero sólo los canales autorizados con productores existentes pueden persistirlos. TEST-010 debe observar in/out en esta vía, no enviar esos tipos fraudulentamente al HTTP público.

## D05 — Mapping, privacidad y límites

Usar [mapping-allowlist](mapping-allowlist.md), derivada del contrato 1.3.0 y revisada contra spec. El adaptador valida antes de proyectar; unknown properties => rejected, no «limpieza» que convierta una entrada inválida en válida. La proyección constituye defensa adicional; no usar dict arbitrario recibido. No usar `vars(event)`/`model_dump` completo como tags.

Sólo propiedades escalares del evento y metadata eventId/schemaVersion, requestId interno no-null. No sessionId/userId/actor/credenciales/clinic UUID/textos libres. Mantener propiedades requeridas con null cuando el contrato lo exige, incluido jurisdiction. value sólo frontend timing; message=NULL; level=info; service=backoffice. Se diseñan pruebas para las 39 allowlists sin crear nuevos productores.

El tamaño de cada raw se calcula en JSON serializado UTF-8 compacto y finito, <=2048 bytes; tags <=2048 bytes y profundidad 2; body stream <=49152 bytes; lote 1–20. Validar sin truncar. Estos límites coinciden con frontend/cola existentes, no son límites productivos medidos. Mantener origin allowlist/no-store/errores genéricos. Logs únicamente conteo/tipo/categoría segura; nunca excepción SQL con parámetros ni raw ValidationError.

## D06 — ADK, versiones e infraestructura

No ADK verificado: reutilizar SQLAlchemy 2.1.1/asyncpg 0.31.0/Alembic 1.20.0 y Pydantic 2.13.5 ya instalados/locked. No importar privados, copiar fuentes ni crear wrappers ADK ficticios. Si después se publica un adk-database adecuado, evaluar versionado/contrato público/compatibilidad en cambio separado con aprobación de dependencia; no bloquear este ejercicio opcionalmente.

`DATABASE_URL` y pool existentes suficientes para desarrollo. No añadir SDK/config Supabase, variable NEXT_PUBLIC, secretos ni pool. Configurar DB aislada sólo en proceso/harness autorizado, sin leer/modificar `.env`. Nuevos GRANT/REVOKE, configuración de despliegue/auth/roles globales o plantillas requieren aprobación específica; no forman cambios silenciosos de este plan.

Inmutabilidad del API: no rutas update/delete. Inmutabilidad DB: revisar quién es dueño de la tabla, rol migrador frente a runtime, INSERT/SELECT necesarios y ausencia de UPDATE/DELETE/TRUNCATE para runtime. El actual rol propietario puede conservar capacidades destructivas; documentar esa brecha y no prometer enforcement. Preparar propuesta de permisos mínima si procede y detener la activación real hasta revisión/autorización, sin modificar el negocio para compensarla.

## D07 — Estrategia de pruebas

| Test | Diseño y evidencia futura |
|---|---|
| TEST-001 | HTTP autenticado con 5 navigation/timing válidos; ACK 5, resultado interno 5/5/0, filas 5 en DB real |
| TEST-002 |3 válidos +2 inválidos estructurales, mismo contexto; ACK 5,5/3/2 internos, filas 3 |
| TEST-003 |4 elementos inválidos no vacíos; ACK 4,4/0/4 internos, cero repositorio/filas |
| TEST-004 | JSON malformado, raíz/lista/ausencia events/non-array/extra envelope/vacío/>20; 4xx, cero inserts |
| TEST-005 | Fallos acquire/execute/commit y error real SQL controlado en DB desechable; 503, rollback/0 filas, sin stored confirmado |
| TEST-006 | Mapping de 39 tipos, fecha con offset y UTC, service/info/NULL, Decimal, units en tags, exclusión metadata |
| TEST-007 | OpenAPI no update/delete; revisar permisos DB efectivos runtime y documentar limitación de owner |
| TEST-008 | Spy execute count=1 y SQL VALUES multirow real; cero execute con todos inválidos |
| TEST-009 | PostgreSQL 16 real fresh/upgrade/constraints/JSONB/índices/default UUID/rollback, dos sesiones para visibilidad tras commit |
| TEST-010 | UI/API de desarrollo sintética: entrada y salida confirmadas y navigation/timing técnico; verificar filas por eventId sin exportar usuario/tokens |
| TEST-011 | Suite backend preexistente completa en DB separada; unit frontend 75 y suite Next existente, checks contractuales |
| TEST-012 | Hashes frontend/modelos/contratos sin cambios; módulo JS real reconoce ACK received y no reintenta; payload/método/URL/headers iguales |
| TEST-013 |401/403/contexto inválido/clinic inactiva/region mismatch/browser server-only/CORS/413; cero insert |
| TEST-014 | Unknown properties/secret markers/cadenas enormes/nesting/NaN/identificadores no permitidos; rechazo y logs/DB sin contenido |
| TEST-015 | Sinks internos/diagnóstico confirmados y error/cancelación; negocio/auditoría intactos, sin recursión ni falso accepted |
| TEST-016 | Reenvío mismo eventId almacena dos copias, cuenta stored por fila; simular respuesta perdida sin declarar exactly-once |

TEST-007 separa ausencia de operaciones de aplicación de permisos DB: evidencia de un rol owner no se etiqueta como INSERT-only. TEST-009 exige PostgreSQL real; SQLite/mocks no sustituyen JSONB/GIN/transacciones. E2E Chrome con UI existente es evidencia separada del smoke Node ya ejecutado.

No ejecutar suites de negocio contra el volumen compartido. Preparar un proyecto/DB temporal con datos exclusivamente sintéticos y demostrar aislamiento antes de pruebas que escriben. Los comandos README de Compose son sólo referencia; elegir un entorno desechable con nombre y conexiones verificadas. Si requiere crear/eliminar DB/contenedores/dependencias, obtener autorización concreta y conservar evidencia de sus límites.

## D08 — Rollback, compatibilidad y entrega

Ante fallo funcional, detener activación de almacenamiento y restaurar comportamiento stub mediante cambio de código revisado/autorizado. Conservar tabla/filas/migración aplicada; no ejecutar reset hard, borrar volúmenes ni downgrade del entorno real. Guardar baseline SHA y diff para revisión. La reversión de código cambia semántica de persistencia: documentar que vuelve a ACK no durable, no ocultarlo.

SchemaVersion 1.3.0 permanece inmutable. Mapper versionado explícitamente; una futura revisión de catálogo debe aprobar nuevas claves y actualizar tests, sin aceptar desconocidos automáticamente. Compatibilidad SQLAlchemy/asyncpg se comprueba en integración sin actualizar dependencias.

Orden: T00/T01 evidencia → aprobación SDD → T02 puro → T03 migración → T04 servicio/sinks → T05 HTTP → T06/T07 → T08/T09 → T10. No marcar IMPLEMENTED hasta código, TESTED hasta ejecución, VERIFIED hasta criterio con evidencia. BLOCKED no es terminado. Commit/push/PR remoto son operaciones distintas con aprobación expresa; preparar sólo borrador revisable hacia main tras pruebas y revisión PASS. Merge siempre aprobación humana. Esta ejecución no crea PR ni draft de una implementación inexistente.


## Plan de reconciliación ejecutado tras «continua» — 2026-12-15

Alcance documental actual: registrar ratificación vigente deADR-001/002/005; completar telemetry-plan.md; concretarDOC-001/TEL-T10-01/AC-STO-11 sinrenumerar; preparar propuesta ypaquete real paraTEL-T10-02; revisar enlaces/fuentes/preservación. No reimplementar, alterar modelo/HTTP/frontend ni ejecutar nuevas operaciones de negocio/migraciones. Se conserva el reporte histórico.

Los pasos R-01/R-02/R-04/R-05 del plan de auditoría se atienden mediante registro actual y secciones aditivas; R-03 prepara material local, no edición remota. La aprobación histórica/evaluador y publicación son estados distintos. [Registro](delivery-reconciliation-2026-12-15.md),[propuesta](pr-update-proposal-2026-12-15.md),[revisión](delivery-review-2026-12-15.md).


## Ejecución posterior: contrato HTTP de tres contadores

Nuevaautorización delpropietario «autorizo este nueva propuesta, adelante». [Incremento específico](http-receipt/plan.md): modeloHTTPseparado,router,clientecompatible,testsreales,OpenAPI/tipos,READMEbilingües yvalidaciónaislada. TEL-STO-005/008 yAC-STO-03/08 actualizados expresamente. Lasdecisiones D02 yreconciliacionesanteriores permanecen como historia, no como prohibición delnuevoalcanceautorizado.
