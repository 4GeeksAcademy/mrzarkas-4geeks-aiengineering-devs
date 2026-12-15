# SDD — Almacenamiento de eventos de telemetría

**Contrato vigente del nuevo incremento:** [HTTP de tres contadores](http-receipt/plan.md), autorizado después de la reconciliación. TEL-STO-005/008 y AC-STO-03/08 se actualizan explícitamente; las descripciones inferiores de ACKreceived y frontendintacto conservan la historia previa y no describen el incremento nuevo.

Revisión iniciada el2026-12-14 y ejecutada el2026-12-15, Europe/Madrid. Rama vigente: `feature/telemetry-event-storage`; baseline `3208eaaaad5c9708436ba554fe6f1502b9f2992d`. Estado: **PASS_FOR_LOCAL_SYNTHETIC_SCOPE**, únicamente para el alcance sintético aprobado. [Informe actual](revalidation-report-2026-12-15.md), [resultados](revalidation-results-2026-12-15.json), [plan autorizado](revalidation-plan-2026-12-15.md).

La implementación integrada conserva la evidencia histórica del2026-12-09,baseline `5b7f17b90b9437cb40fa9ac2a5d1cc8f087952d1`; la auditoría del2026-12-14 aportó pruebas enfocadas en memoria/Node. El desarrollador autorizó el plan concreto con «adelante» el2026-12-15: PostgreSQL/migraciones/full849sin skips,Next73/tipos y Chrome/SQL independiente ahora tienen evidencia nueva. Recursos temporales retirados,producto intacto. AUD-01 y gates de uso real permanecen fuera de alcance.

## Objetivo, dominio y alcance

Objetivo de la revisión vigente: revalidar el almacenamiento ya existente, conservar los contratos y registrar evidencia actual sin reconstruir componentes. No se propone código de producto. La descripción de implementación siguiente conserva el alcance original; sus instrucciones de crear/modificar no programan nuevas tareas para esta rama. AUD-01 (captura general Next) se mantiene fuera del alcance aprobado y no se presenta como resuelto.

Sustituir los receptores no persistentes existentes por almacenamiento PostgreSQL local, transaccional y masivo, sin crear aplicación, cambiar frontend, modelos de API o catálogo. HealthCore opera 12 clínicas US/UK y el repositorio es un prototipo pre-MVP sintético. Telemetría de negocio deriva de hechos existentes de inventario/incidencias y telemetría técnica de productores existentes; no de historias clínicas, nuevos dashboards ni nuevas entidades.

Incluye una tabla, migración nueva, mapping/validación independientes, repositorio y servicio pequeños, sustitución del HTTP stub y adaptadores de sus sinks internos, pruebas y evidencia. Excluye consultas/CRUD, cambios de negocio, Supabase SDK, ADK fuente, brokers, nuevos workers, idempotencia persistente, purgas y despliegue. Frontend completo y `schemas.py` permanecen intactos. Archivos Memory Bank/Rules/empresariales y migraciones anteriores quedan fuera de alcance.

## Estado y contrato verificados

Ver [discovery](discovery.md): baseline con receptor autenticado200 sin persistencia; actualmente persiste eventos; TelemetryService operativo en prueba HTTP aislada; inventario captura en sinks internos. Contrato JSON 1.3.0,39 tipos; `TelemetryEvent` unión discriminada estricta, properties extras prohibidas, timezone obligatorio. El lote actual es objeto cerrado con `events` de1–20. eventId/timestamp/sessionId/userId/event_type/schemaVersion/requestId/properties son requeridos por evento, con null sólo donde el esquema lo admite. `TelemetryReceipt` contiene únicamente received y el frontend comprueba exactamente una clave.

## Requisitos EARS de Git

| ID | Requisito |
|---|---|
| TEL-GIT-001 | WHEN se trabaje en el incremento HTTP autorizado, THE development agent SHALL mantener sus cambios en `feature/telemetry-http-receipt`. |
| TEL-GIT-002 | WHEN se cree la rama, THE SYSTEM SHALL partir de main con diseño/captura anteriores efectivamente integrados. |
| TEL-GIT-003 | IF falta integración obligatoria, THEN THE SYSTEM SHALL registrar BLOCKED y cambios pendientes, sin merge automático. |
| TEL-GIT-004 | IF existen cambios/divergencias que arriesgan trabajo, THEN THE SYSTEM SHALL preservarlos y documentarlos antes de operaciones que los afecten. |
| TEL-GIT-005 | WHEN termine preflight, THE SYSTEM SHALL registrar origen, trabajo, SHA, integración, cambios previos y dependencias. |
| TEL-GIT-006 | WHILE se desarrolla el ejercicio, THE SYSTEM SHALL evitar cambios directos en main. |

TEL-GIT-001 se actualiza expresamente por TEL-STO-INIT-003 y la nueva rama autorizada en la solicitud del 2026-12-14. Su nombre anterior `feature/telemetryEventStorage` corresponde a la entrega histórica integrada; esa rama no se reutiliza ni modifica. Los seis requisitos TEL-STO-INIT-001–006 del prompt están verificados en discovery y siguen limitando cambios a documentación hasta aprobación expresa del alcance siguiente.

## Requisitos EARS de revalidación — revisión 2026-12-14

Estos requisitos describen el trabajo del agente y sus evidencias, no cambian el contrato público ni añaden funcionalidades al producto.

| ID | Prioridad / tipo | Requisito y aceptación |
| --- | --- | --- |
| TEL-RV-001 | P0 / State-driven | WHILE la ejecución aislada no esté expresamente autorizada, THE development agent SHALL limitar cambios a evidencia y SDD. Aceptación: ningún recurso DB/container/red nuevo ni cambio de producto antes de autorización. |
| TEL-RV-002 | P0 / Event-driven | WHEN se preparen pruebas SQL, THE development agent SHALL demostrar que utilizan sólo PostgreSQL16 nuevo con tmpfs, etiqueta de esta ejecución, puertos loopback y bases sintéticas independientes. Aceptación: identidad/montajes/conexiones comprobados antes de migraciones o tests. |
| TEL-RV-003 | P0 / Ubiquitous | THE development agent SHALL preservar frontend, modelos, contratos, ramas anteriores y evidencia histórica, separando los resultados nuevos de los anteriores. Aceptación: hashes/ref intactos, outputs temporales y revisión final del diff. |
| TEL-RV-004 | P0 / Event-driven | WHEN se revaliden los criterios SQL/E2E/regresión, THE development agent SHALL registrar resultados reales, skips y límites por criterio sin atribuir PASS a una comprobación no ejecutada. Aceptación: JUnit/logs/observación independiente y matriz actual; cero skips obligatorios para AC-STO-10. |
| TEL-RV-005 | P0 / Unwanted behavior | IF falla un guard de aislamiento, falta tooling aprobado o una prueba obligatoria falla, THEN THE development agent SHALL detener la etapa afectada y registrar el bloqueo o fallo sin modificar producto, dependencias ni entorno compartido. Aceptación: diagnóstico y siguiente acción revisable; limpieza sólo de recursos propios autorizados. |

Aceptación de la revisión documental: RV-AC-01 rama/baselines e historia distinguidas; RV-AC-02 alcance sin nueva implementación y AUD-01 diferido; RV-AC-03 operaciones aisladas y permisos concretos; RV-AC-04 requisitos/tareas/criterios trazables; RV-AC-05 archivos y evidencia anteriores preservados; RV-AC-06 validación documental PASS. Estos criterios no sustituyen AC-STO-01–11 del almacenamiento.

## Requisitos funcionales EARS

TEL-STO-002 y 005 fueron revisados por autorización explícita del desarrollador en esta sesión. El resto conserva el sentido del baseline. La forma literal anterior de 002 exigía `TelemetryEvent.model_validate(raw)` y 005 tres claves HTTP; ambas son incompatibles con las restricciones observadas. No se declara cumplimiento literal de esas dos formulaciones originales. Véase ADR-002.

| ID | Requisito vigente |
|---|---|
| TEL-STO-001 | WHEN llegue un envelope válido con arreglo events, THE SYSTEM SHALL admitir sus elementos crudos para validación individual, sin tipar todos previamente como TelemetryEvent. |
| TEL-STO-002 | WHEN se valide un elemento, THE SYSTEM SHALL usar un `TypeAdapter(TelemetryEvent).validate_python(raw)` reutilizable, sin modificar ni duplicar TelemetryEvent. |
| TEL-STO-003 | WHEN haya elementos inválidos en un lote válido, THE SYSTEM SHALL contabilizarlos individualmente como rejected y continuar con los válidos. |
| TEL-STO-004 | WHEN haya eventos válidos, THE SYSTEM SHALL insertar todos con una única operación lógica bulk insert dentro de una transacción PostgreSQL; sin INSERT por evento. |
| TEL-STO-005 | WHEN termine correctamente el lote, THE SYSTEM SHALL devolver HTTP 200 con exactamente received/stored/rejected, enteros no negativos con received=stored+rejected y stored confirmado tras commit. |
| TEL-STO-006 | IF JSON/envelope/events no es válido, THEN THE SYSTEM SHALL responder 4xx sin inserciones; un elemento inválido dentro del arreglo no invalida el envelope. |
| TEL-STO-007 | IF falla conexión/insert/commit, THEN THE SYSTEM SHALL rollback cuando proceda y responder error HTTP sin recibo de éxito ni stored confirmado. |
| TEL-STO-008 | WHILE el frontend use su contrato 1.3.0, THE SYSTEM SHALL conservar URL, POST, headers y entrada; el cliente autorizado SHALL admitir ACK legacy y de tres contadores con validación estricta durante transición. |
| TEL-STO-009 | ONCE se persista un evento, THE SYSTEM SHALL tratarlo como inmutable y no ofrecer actualización/eliminación mediante la aplicación. |
| TEL-STO-010 | WHEN se mapee un evento válido, THE SYSTEM SHALL conservar dimensiones autorizadas por catálogo mediante allowlist explícita, sin campos arbitrarios. |

La igualdad de 005 sólo se aplica al resultado de un lote terminado satisfactoriamente; no se devuelve ese resultado como éxito ante error de DB. ACK received expresa procesamiento del lote, no que cada elemento recibido se almacenó. El frontend ya valida su contenido, por lo que los lotes normales válidos confirman almacenamiento completo; nunca presentar su contador received como una consulta autoritativa de filas.

## Requisitos no funcionales EARS

| ID | Requisito |
|---|---|
| TEL-NFR-001 | WHEN se procese HTTP, THE SYSTEM SHALL preservar Bearer, contexto firmado, comparación de identidad/región/entorno, revalidación clínica, admisión de productor y CORS existentes. |
| TEL-NFR-002 | WHEN se evalúe un lote, THE SYSTEM SHALL aplicar límites1–20,48 KiB/request y2 KiB por elemento serializado; no truncar ni normalizar contenido inválido. |
| TEL-NFR-003 | WHEN se construya tags, THE SYSTEM SHALL admitir sólo claves/tipos del evento1.3.0, profundidad máxima2 del objeto tags (objeto raíz y valores escalares), tamaño serializado máximo2 KiB, sin texto libre/secretos/payload arbitrario. |
| TEL-NFR-004 | WHEN se persista un lote, THE SYSTEM SHALL usar el pool/SessionLocal existente, una sesión del lote cerrada por context manager y una transacción propia; no abrir conexión por evento. |
| TEL-NFR-005 | IF falla telemetría de un productor interno, THEN THE SYSTEM SHALL conservar la respuesta/auditoría de negocio y no reportar almacenamiento confirmado; diagnóstico sin recursión. |
| TEL-NFR-006 | WHILE no haya política aprobada de retención, THE SYSTEM SHALL documentar la ausencia, no introducir purgas y limitar activación a datos sintéticos aislados autorizados. |
| TEL-NFR-007 | WHEN se registren errores/conteos, THE SYSTEM SHALL excluir payloads, identidades, tokens, SQL parametrizado y textos de excepciones; sólo categorías y conteos seguros. |

### Validación y seguridad: orden determinista

1. Preservar límite de stream antes de parsing; envelope nuevo separado con extra forbid, strict, `events: list[Any]`, min1/max20. No editar TelemetryBatch existente: lo siguen usando otros consumidores/tests.
2. Autenticar y validar credencial/contexto a nivel request. Fallo401/403/404/422 según política existente o503 por indisponibilidad, sin insert. No permitir que un elemento inválido evite los controles globales.
3. Para cada raw, validar con TypeAdapter. Escalares/null/arrays/unknown type/versión incorrecta/extras/fechas/NaN/tamaño excesivo => rejected individual. No copiar errores Pydantic a respuesta/log.
4. Para elementos estructuralmente válidos, comprobar admisión y correspondencia con contexto. Un tipo servidor afirmado por navegador o mismatch de identidad/región conserva 403 del lote completo y cero insert. La aceptación parcial es de validación, no una rebaja de autorización. Los permisos siguen siendo precondición de los tests mixtos.
5. Mapping puro y validación de límites. Sin válidos: ningún acceso de escritura y resultado N/0/N. Con válidos: un insert, commit, resultado N/V/N-V. El fallo DB produce503 saneado/no-store, sin éxito parcial.

Lote vacío y21 elementos son 422, no 200; arrays válidos no vacíos pueden contener cualquier JSON antes de la validación individual. Las formas sintácticas JSON no finitas se rechazan en validación; no transformarlas a null. Se preservan diagnósticos contractuales existentes sin enviar contenido rechazado al sink.

## Modelo PostgreSQL

| Columna | Tipo/restricción |
|---|---|
| id | UUID PRIMARY KEY DEFAULT gen_random_uuid() |
| timestamp | TIMESTAMPTZ NOT NULL |
| service | TEXT NOT NULL |
| event_type | TEXT NOT NULL |
| level | TEXT NOT NULL DEFAULT 'info' |
| value | NUMERIC NULL |
| message | TEXT NULL |
| tags | JSONB NOT NULL DEFAULT '{}'::jsonb |

CHECK `level IN ('info','warn','error')`, nombre `ck_telemetry_events_level`. El mapping inicial sólo emite info: el contrato no contiene severidad. No inferir severidad a partir del nombre del evento. Índices obligatorios: `ix_telemetry_events_timestamp` B-tree(timestamp), `ix_telemetry_events_event_type` B-tree(event_type), `ix_telemetry_events_tags` GIN(tags), opclass PostgreSQL por defecto jsonb_ops. Nueva revisión implementada `0014_telemetry_events`, down_revision `0013_inventory_flows`; head único0014 verificado. No tablas de negocio/FK nuevas ni cambio de revisiones existentes.

PostgreSQL 16 proporciona gen_random_uuid; comprobarlo en integración, sin añadir extensión/SDK por defecto. Sin UNIQUE adicional, UPSERT, triggers de dedup o particionado en este ejercicio.

## Mapping determinista

| Destino | Fuente/política |
|---|---|
| timestamp | Parsear event.timestamp con datetime.fromisoformat, timezone obligatorio, normalizar a UTC conservando instante |
| service | Constante autorizada `backoffice`, tanto HTTP como hechos internos de este backoffice |
| event_type | event.event_type intacto |
| level | `info` |
| value | Sólo frontend_timing_measured.properties.value; Decimal desde representación decimal del número validado, finito; otros eventos NULL |
| message | NULL; sin descripción ni reason text libre autorizado |
| tags | Proyección por evento de [allowlist](mapping-allowlist.md), excluyendo value ya proyectado; metadata propuesta en la tabla inferior |

Todas las otras propiedades numéricas del catálogo permanecen en tags (durationMs, statusCode, hits/misses, etc.): no escoger arbitrariamente una magnitud distinta para value ni perder unidades. metric se conserva cuando value existe; timestamps de periodo permanecen como strings contractuales. No renombrar dimensiones ni inferir UUID/clínica desde seudónimos.

| Campo del evento | Regla de persistencia propuesta |
|---|---|
| eventId | Guardar en tags para correlación/diagnóstico de reenvíos; no usar como PK ni deduplicar |
| schemaVersion | Guardar 1.3.0 en tags para interpretar contrato histórico |
| sessionId | Validar/contextualizar, no persistir por defecto; no necesidad analítica explícita en este almacenamiento |
| userId | Validar contra actor/seudónimo, no persistir; minimización, no perfil de usuario |
| requestId | Sólo valor no-null de sink interno confiable para correlación documentada; excluir de persistencia HTTP; el frontend actual envía null y los diagnósticos frontend lo exigen |

La allowlist conserva seudónimos de recursos que ya forman parte del catálogo por su utilidad de correlación operacional. Seudonimización no equivale a anonimización. Esa proyección y su retención requieren revisión de Claire antes de datos personales/uso real. jurisdiction null sigue siendo general; no imputar US/UK. DB local compartida sólo para sintéticos, sin afirmar separación física/regulatoria a partir de tags.

## Duplicación, rendimiento, conexiones y retención

El frontend asigna eventId UUID y reintenta el mismo lote hasta tres veces adicionales ante fallos recuperables/ACK inválido. Respuesta perdida tras commit puede duplicar filas: cada copia cuenta stored. No activar UNIQUE/UPSERT porque introduciría un tercer resultado (duplicado) y rompería `received=stored+rejected` si no se define. Mejora futura: clave de región de procesamiento confiable + eventId, con política explícita de duplicado/TTL/contadores y revisión. No usar jurisdiction null como región global.

Colas actuales son efímeras; almacenamiento de los lotes que alcanzan commit no garantiza entrega de todo evento capturado. Timeout interno 1 s y HTTP frontend 5 s deben verificarse con el pool; cancelación/timeout durante commit puede dejar resultado incierto, no garantía exactly-once. No aumentar tiempos ni introducir otra cola silenciosamente. Medir 20 eventos, coste SQL y devolución de conexiones; sin promesas de throughput productivo.

El plan histórico propone 30 días técnicos/7 días UX/13 meses agregados, sin aprobación. Este SDD no adopta esos plazos como política. Inmutabilidad operativa no prohíbe una futura disposición administrativa autorizada por privacidad/retención. No DELETE automático ni downgrade destructivo sobre datos existentes.

## Criterios de aceptación

| ID | Criterio y evidencia requerida |
|---|---|
| AC-STO-01 | Baseline/rama trazables y todo diff en rama objetivo; TEST-GIT-001–004 |
| AC-STO-02 | Tabla, tipos, default UUID, CHECK y tres índices reales; TEST-009 |
| AC-STO-03 | Lotes 5 válidos /3+2 /4 inválidos: bodies HTTP 5/5/0, 5/3/2, 4/0/4 y filas 5/3/0; TEST-001–003 |
| AC-STO-04 | Envelope inválido 4xx cero inserts, permisos/contexto conservados; TEST-004/013 |
| AC-STO-05 | Un bulk insert transaccional, rollback/error sin falsos éxitos; TEST-005/008/009 |
| AC-STO-06 | Mapping/allowlist, timezone/value/minimización/unknowns; TEST-006/014 |
| AC-STO-07 | Sin rutas update/delete, revisión permisos runtime versus migrator; TEST-007 |
| AC-STO-08 | Modelos de eventos/JSON intactos y adaptación ACK frontend explícitamente autorizada, compatible con ambos formatos y sin retries ante rechazo parcial; TEST-012 |
| AC-STO-09 | E2E sintético in/out y evento técnico persisten vía fuentes correctas; TEST-010 |
| AC-STO-10 | Regresión preexistente sin fallos ni skips obligatorios; TEST-011 |
| AC-STO-11 | Documentación y evidencia reflejan IMPLEMENTED/TESTED/VERIFIED/BLOCKED; revisión de entrega válida para alcance ejecutado |

## Riesgos y dependencias

El desarrollador autorizó implementar el SDD mediante «pues dale» tras la pregunta concreta sobre almacenamiento/sinks/pruebas locales. PostgreSQL 16 aislado y permisos de un rol QA INSERT-only fueron probados. El rol Compose propietario no demuestra append-only; revisar y documentar antes de afirmar enforcement DB. Si restringir permisos/infra es imprescindible, solicitar alcance explícito, sin cambiar roles globales de negocio. Cambios de sinks internos son necesarios para TEST-010 y están incluidos en el SDD autorizado. Retención, tratamiento de seudónimos y ubicación de almacenamiento siguen pendientes de Cumplimiento/Gobierno del Dato para uso real. ADK es opcional y no bloquea. Inventario/otros eventos con cobertura parcial no se convierten en fuentes completas por persistirlos.

## Evidencia de implementación

Ver [estado y aceptación actuales](implementation-status.md):849 backend sin skips,75Node de telemetría,73 backoffice,checks de tipos/contratos y E2E Chrome con observación DB independiente. Frontend/modelos/contratos conservan140 hashes de baseline. La captura técnica E2E usa legacy y el inventario Next; config de captura general Next anuncia origen interno0.0.0.0:3100 en el proxy probado, limitación preexistente documentada sin modificar frontend. No aprobación real de Claire ni despliegue compartido.

## Incremento Next posteriormente autorizado — 2026-12-15

El desarrollador autorizó elparche concreto para AUD-01 ysu validación aislada. La excepción de frontend se limita aconfigroute/runtime,pruebas yREADMEs bilingües,ocho rutas;se conserva elresto delscope/modelos/JSON/backend/env/infra. Config devuelve `/telemetry/events` relativo a raíz ybootstrap lo resuelve contra elorigen delnavegador,sin confiar enheaders dehost ni admitir destinos relativos arbitrarios. Contexto/ACK/contrato permanecen iguales.

[Informe delincremento](next-origin-fix-2026-12-15.md),[evidencia](next-origin-fix-results-2026-12-15.json): Node78,Next78/tipos/build,ChromeNextgeneral200ySQLexacto,legacy/inventario201/200 ysaldo4. AUD-01 queda resuelto enestas fuentes yQA;la activación de laimagen enstackhabitual siguependiente. Losestados previos defrontendintacto/AUD-01fuera delscope describen las fasesanteriores,y no niegan esta autorizaciónposterior. Ningún contrato funcional backend cambió.

Laactivación posterior fue autorizada con «ejecuta1y2» ysecompletó eneldesarrollo habitual: candidaterevisada,Dockerfile/configintactos,sóloNextrecreado,proxyrecargado paraactualizarDNS,saludHTTP200yChrome/SQL4eventos. API/DB/Qdrant/web/proxy/db-init conservanIDs/imágenes/montajes;negocioyhead0014iguales. [Informe](next-activation-2026-12-15.md),[resultados](next-activation-results-2026-12-15.json). Noautorización deproducción nioperacionesGit.


## Reconciliación documental autorizada — 2026-12-15

Después de la auditoría, el propietario respondió «continua» a conservar received y completar documentación/material antes de publicar. [Registro actual](delivery-reconciliation-2026-12-15.md). Se ratifican desde ahora TEL-STO-002/005/008 yADR-001/002/005; no se inventa evidencia independiente de su aprobación histórica ni se cambia la aceptación literal del original.

AC-STO-11/TEL-T10-01/DOC-001 se concretan documentalmente: la sección PostgreSQL1.3.0 debe existir en docs/telemetry/telemetry-plan.md y cubrir envelope→DB, properties→tags/allowlist/value, metadata,UTC,servicio/nivel,validación parcial,bulk/transacción yACKreal con desviaciones. El paquete debe distinguir fuente/fecha/base de capturas,E2E ysmokemixto. TEL-T10-02 prepara título/body exactos paraPR2 yconfirmación frontend histórica; no declara publicación ejecutada.

Este complemento conserva los IDs y el historial. A=FAILliteral mientras no se acepte formalmente la desviación; el SDD vigente se evalúa contra la ratificación actual y documentación completada, separado del diagnóstico histórico. [Propuesta PR](pr-update-proposal-2026-12-15.md),[evidencia](delivery-evidence-2026-12-15.json),[revisión actual](delivery-review-2026-12-15.md).


## Incremento HTTP posterior aprobado por el propietario

Autorización: «autorizo este nueva propuesta, adelante», después de aprobar PostgreSQL/TypeAdapter ysolicitar elbodyoriginal. La excepción frontend sustituye sólo elACK; eventos/modelo/BD/sinks no cambian. El cliente acepta una o tres claves durante transición; las nuevas cuentas deben ser enteros no negativos,N=M+R,N=tamaño. Rejected>0 conACKcorrecto no provoca reenvío del lote. El backend expone exactamente tres claves sólo despuésdecommit; erroresDBsiguen503.

Este incremento satisface la formaHTTPoriginal yrequiere evidencia nueva; no reescribe losresultadosanteriores ni afirmaqueestenuevofrontendquedaintacto. [Plan/criterios](http-receipt/plan.md). La aprobación anterior depublicacióndocumental noautoriza commits/push/PRfuncionales porinferencia.
