## Arranque local por defecto con RAG — 2026-11-29

## Ubicación vigente del ETL

El ETL y sus flows viven en `data/pipelines/business_performance/src/healthcore_business_performance/`. La API central conserva HTTP, permisos, DTO y modelos compartidos. `app.reporting.service` traduce errores HTTP y delega en `healthcore_business_performance.requests`: `monthly_pack`, `run_status` y `submit`. El POST conserva202 y el worker ejecuta después la solicitud durable. No hay implementación ETL duplicada. El paquete se incluye en la rueda de la API mediante Hatch force-include; pytest añade su src y Docker copia la carpeta. Los estados antiguos de preparación son historia anterior al traslado.

Desde la raíz del repositorio,con el .env privado existente:

```sh
podman compose up -d
```

El .env local configura RAG_ENABLED=true. Qdrant arranca sin perfil adicional;
la API espera a su healthcheck /readyz. Los servicios de aplicación usan
pull_policy: build para incorporar el código actual. COMPOSE_PARALLEL_LIMIT=1
evita builds Next.js simultáneos en la VM local de2GB. El primer build puede
llevar más tiempo; se reutiliza caché. Plantillas conservan RAG_ENABLED=false
para entornos todavía sin preparar.

URLs: web http://localhost:3000,backoffice http://localhost:3001/next,
consultas http://localhost:3001/next/knowledge,API http://localhost:8080/docs.
Se necesita JWT de desarrollo autorizado: admin/technology o responsibleArea
patientAccess. BACKEND_URL=http://backend:8000 es interno entre contenedores.

El proyecto sigue siendo healthcore-inventory-validation y conserva su volumen
mvp-postgres-data. Qdrant reutiliza el volumen externo ya indexado
healthcore-rag-validation_rag-qdrant-data (override RAG_QDRANT_VOLUME_NAME).
Este host ya tiene índice de las cuatro políticas. Volumen,índice o claves ausentes
son fallo explícito de preparación; startup no indexa ni inventa datos. Un entorno
nuevo requiere configuración privada aprobada e indexación explícita. No borrar
volúmenes ni indexar desde macOS concurrentemente con lectores de la VM. Aquí no
se necesita compose.env temporal ni override de red adicional.

Arranque local expresamente autorizado; sin aprobación clínica,producción,
commit,push o PR. Evidencia vigente:
[default-start](../../docs/specs/rag-knowledge-base/default-compose-start.md).

## Cierre interno de fuentes sintéticas — 2026-12-17

Continuación: extracción/staging de entradas comparte este snapshot consistente.
`healthcore_business_performance.extraction` persiste corrida, manifiesto y entradas canónicas en
un commit, nuevas auxiliares reporting0020. El cálculo puro de cuatro KPI y staging
atómico0021 produce checkpoint Transformed verificado. Publisher interno0022
confirma destino/marker Completed/generación con leases/fencing y revalidación
de fuente. Cuatro rutas reporting de lectura/status/solicitud durable/polling con
scope firmado y worker manual dev/test; controles sólo servidor, sin inferir
cobertura.976tests pasan,16API/worker y replay final de ventana expirada verificado.
Prefect3 local y programación mensual opt-in disponibles mediante
`uv run --frozen reporting-orchestrate --plan --at 2027-05-01T00:15:00+00:00`.
README de app/reporting describe ejecución regional y límites sintéticos.
Sin despliegue compartido; auth/fuente/checkpoints intactos.
Uso, retries y límites: [IO interno](app/reporting/README.es.md).

`app.telemetry.source_closure.close_sources` evalúa un mes UTC y país, y persiste
su resultado en `telemetry_source_closure` (nueva Alembic0019). Sin ruta HTTP ni
caller programado. El caller aporta UUID de ejecución y `SyntheticClosureControl`:
digests de catálogo/evidencia, clínicas esperadas, intervalos de cobertura y
denominadores independientes. Sin control, `Incomplete`; silencio, outbox vacío
o checkpoint no prueban cero.

Inventory y las cuatro fuentes de negocio se leen en un snapshot READ ONLY,
REPEATABLE READ. Campos/capturas/receipts ausentes, conflictos de ámbito/moneda,
lotes desconocidos o entrega pendiente impiden `Complete`. Duplicados idénticos
cuentan una vez; contenido conflictivo bloquea. Consumo cuenta eventos, no unidades.
El mes se determina por fecha del hecho, no receipt/creación del outbox. El perfil
sintético admite dos meses cerrados; meses anteriores requieren digest de backfill
manual explícito. Calendario sólo2027. Sin activar schedules ni grants.

Una transacción separada guarda recuentos regionales, motivos tipados, ámbito,
versiones/digests y hora real del snapshot de la base. No carga actor, motivo,
mensaje ni tags arbitrarios. El mismo UUID recupera el snapshot confirmado; nueva
generación necesita otro UUID. Ante ACK de commit desconocido, consultar
`read_manifest` antes de crear otra ejecución. Append-only es una regla de la
aplicación, no un nuevo grant de base de datos.

Sólo sintético: controles son fixtures explícitos, no certificados operativos
integrados. Publicación mensual sólo interna/sintética; sin ETL programado completo,
reconstrucción histórica
o aprobación clínica/producción. Dos fixtures no certifican doce clínicas reales.
La lectura materializa datos regionales; límites de escala y adquisición confiable
de cobertura real quedan pendientes. Retención/acceso internacional necesitan
revisión real. [Alcance y evidencia](../../docs/specs/business-performance-pipeline/source-closure-plan.md).

# API central de HealthCore

El servicio FastAPI compartido existente contiene incidencias, Management, catálogos, Compliance, autenticación y telemetría local. Sigue siendo un prototipo pre-MVP sintético. Alcance y límites vigentes: [estado de entrega](../../docs/specs/telemetry-event-capture/delivery-status.md).

## Requisitos

- Python 3.12 y `uv` para ejecución local.
- Docker o Podman con Compose para ejecución en contenedor.

## Arranque local

Desde este directorio:

```sh
uv sync --frozen
uv run --no-sync uvicorn app.main:app --reload
```

Desde la raíz del repositorio, arrancar el contenedor:

```sh
cp .env.example .env
# Completar .env según la guía integrada enlazada abajo.
docker compose up --build
# Usuarios de Podman: podman compose up --build
```

Compose inicia PostgreSQL, aplica migraciones Alembic, carga los catálogos
provisionales y los datos sintéticos de referencia, y después inicia la API y
la web y el backoffice Next.js. Abrir `http://localhost:3001/next` para la UI y
`http://localhost:8080/health` para comprobar la API. Las credenciales de base
de datos y la clave JWT se generan localmente en el `.env` raíz;
`.env.example` contiene solo los nombres de variables. Git ignora `.env`.

Detener con `docker compose down`. No borrar volúmenes de base de datos.

## PostgreSQL, SQLAlchemy y Alembic

La conexión se recibe mediante `DATABASE_URL` y no se almacena en el repositorio. La URL debe usar el dialecto asíncrono de SQLAlchemy:

```env
DATABASE_URL=postgresql+asyncpg://USER:PASSWORD@HOST:5432/DATABASE?ssl=require
```

Con una base disponible, ejecutar las migraciones desde esta carpeta:

```sh
uv run --no-sync alembic upgrade head
```

Consultar la revisión actual:

```sh
uv run --no-sync alembic current
```

Sin `DATABASE_URL`, la API puede arrancar y responder `/health`, pero Alembic y las operaciones de base de datos fallarán explícitamente porque necesitan una conexión.

DATABASE_URL del .env raíz debe usar el hostname del servicio `db`. No incluir credenciales reales en
`env.example` ni en Git.

Después de aplicar las migraciones, cargar los catálogos con:

```sh
uv run --no-sync seed-catalogs
```

La imagen instala la API como paquete y genera el ejecutable a partir de
`[project.scripts]`. Con Podman puede ejecutarse dentro del contenedor:

```sh
podman compose exec backend uv run --no-sync seed-catalogs
```

Documentación en inglés: [README.md](./README.md).

## Stack contenedorizado integrado

El Compose raíz inicia PostgreSQL, aplica las migraciones existentes y los
seeds sintéticos mediante `db-init`, y después inicia la API compartida,
la web Next.js en el puerto 3000 y el backoffice Next.js en 3001 (Management en
`/next/management/catalogs`). El legado sigue en `/index.html#/incidents` y
`/management/` del puerto 3001. Todos usan el `.env` raíz y la misma base de datos. Consulta
la [guía](../../uis/website/README.es.md).
`GET /status` ejecuta `SELECT 1`, devolviendo HTTP 200 con
`{"status":"ok","database":"connected"}` o HTTP 503 con
`{"status":"error","database":"unavailable"}`. `/health` no cambia.
Python 3.12 conserva la restricción del paquete existente. Los requisitos
fijados se comparan con uv.lock y se instalan con uv pip; uv sync instala
el proyecto. La etapa test incluye las dependencias de desarrollo.

Pruebas de estado sin PostgreSQL: `uv run --no-sync pytest tests/test_status.py -q`.
Suite completa desde la raíz: `docker compose --profile test run --rm test`.
La suite modifica registros sintéticos: usar solo la base local de desarrollo.

Los contratos de lectura de Incident y ComplianceReview son independientes de
los esquemas de entrada y conservan los campos publicados. Las pruebas de
contrato comprueban los campos exactos, el filtrado de atributos ORM y los
esquemas de las rutas; las pruebas HTTP de Management también comprueban los
contenedores de colecciones y las respuestas de escritura.
Las comprobaciones de Management cubren las once operaciones OpenAPI,
paginación y filtros de auditoría, además del rechazo de campos gestionados
por servidor en los PATCH de valores de catálogo y clínicas.

## Política de respuesta de auditoría

La política aprobada para el entorno sintético conserva identificadores,
referencias y timestamps. Los snapshots utilizan allowlists por evento y
validación estricta de Pydantic. Los valores no nulos de title, description y
label en snapshots, y los motivos de auditoría Management e historiales de
incidencias, se devuelven como `[REDACTED]`; null sigue siendo null. Se excluyen
campos desconocidos o inválidos. `_redacted: true` dentro del snapshot señala
contenido ocultado. Eventos desconocidos o listas raíz devuelven sólo ese
marcador; se conservan listas jurisdiction_ids en eventos de cobertura. Las
referencias históricas de revisión `"None"` conservan su representación original.
La misma proyección se aplica a eventos actuales e históricos, sin reescribir
registros ni cambiar retención o permisos. Las claves técnicas siguen visibles
bajo el acceso existente; validar su sintaxis no detecta de forma general
secretos incorporados en valores de identificadores. El backoffice conserva
la presentación de motivos, ahora como el marcador de redacción.

Cierre de serialización (2026-10-31): 145 pruebas superadas con PostgreSQL sintética; 28 operaciones y rutas de documentación verificadas. Las anotaciones OpenAPI describen errores existentes (detail string o lista de validación), sin cambiar su ejecución. Véase ../../docs/serialization-audit.md para redacción aprobada, mediciones, pruebas manuales Swagger y límites. No implica aprobación de producción.

## Caché TTL de catálogos (desarrollo sintético)

Catálogo activo: 60 s; páginas de valores Management: 30 s, JSON por worker.
Cada petición autentica/autoriza y consulta metadata del catálogo. Claves digest
de identidad/rol/área, catálogo, version+updated_at, namespace y página.
Create/update/activation existentes avanzan generación; entradas antiguas quedan
inaccesibles. Fechas/flags del catálogo activo se filtran en UTC en cada hit,
incluso activaciones futuras. No se almacenan sesiones ORM ni peticiones.
Límites: 256 entradas, 8 MiB de payload JSON y 256 KiB por entrada; 64 locks fijos,
espera máxima 2 s antes de bypass al origen. Errores fuente se conservan.
Escrituras externas deben avanzar metadata o usar bypass. Sin aprobación de
producción, Redis, cambios de auth/auditoría/migraciones.
Pruebas: `podman compose --profile test run --no-deps --build --rm test`.
Benchmark explícito (una línea): `podman compose --profile test run --no-deps --rm test uv run --no-sync python tests/benchmark_caching.py`.
Inserta 200 valores sintéticos sin commit, revierte y verifica conteos.
Ver docs/CACHING_REPORT.md para resultados y límites.


Validación explícita de caché entre procesos (datos sintéticos, base aislada):
`podman compose --profile test run --no-deps --build --rm test uv run --no-sync python tests/validate_caching_workers.py`.
Requiere permiso PostgreSQL CREATE/DROP DATABASE; crea y elimina únicamente una
base temporal de validación. No se ejecuta durante la colección de pytest.
Evidencia: `docs/caching-workers.json` y `docs/CACHING_REPORT.md`.

## Almacenamiento de telemetría (opt-in, alcance local sintético)

`POST /telemetry/events` persiste los eventos válidos en PostgreSQL mediante un
INSERT multi-row y una transacción por lote. La revisión Alembic
`0014_telemetry_events` crea la tabla UUID/TIMESTAMPTZ/NUMERIC/JSONB y los índices
B-tree timestamp/event_type y GIN tags. No cambia tablas de negocio ni revisiones
anteriores. Aplicar migraciones sólo en una base de desarrollo autorizada con
el comando Alembic existente.

El contrato sigue en1.3.0. Frontend,TelemetryService,modelos publicados,URL,
método y ACK siguen intactos: HTTP 200 `{"received":N}`. Pydantic TypeAdapter
reutiliza la unión discriminada existente. Dentro de un envelope válido
(1..20 eventos,48KiB), los elementos inválidos se rechazan individualmente y los
válidos se almacenan juntos. Los contadores internos received/stored/rejected
cumplen received=stored+rejected tras finalizar/confirmar commit. Un fallo DB
revierte la transacción y devuelve 503 seguro, sin recibo de éxito. Un fallo de
autenticación/contexto/admisión rechaza todo el lote sin insertar. Se conservan
los cinco tipos técnicos y dos diagnósticos browser; el navegador no puede
atribuirse hechos de inventario del servidor.

ServerQueue y el sink diagnóstico existentes usan el mismo servicio de
persistencia, sin cambiar triggers,agrupación ni timeout 1s del sink. Los commits
y auditoría de negocio quedan separados del fallo de telemetría. Se reutilizan
DATABASE_URL,engine y pool SessionLocal: sin proveedor,SDK,pool ni dependencia
adicional. Telemetría permanece deshabilitada por defecto y requiere los mismos
keyrings generales/regionales y contexto firmado.

Mapping explícito por evento: service backoffice,level info,message NULL; sólo
value de frontend timing se proyecta a NUMERIC. Tags conserva dimensiones
permitidas,eventId/schemaVersion y requestId interno confiable no-null;
userId/sessionId se validan pero no se guardan. Propiedades desconocidas rechazan
el evento. No hay rutas update/delete/query de telemetría,dedup ni purgas.
Respuestas perdidas pueden duplicar filas. Antes de activar uso real se necesita
un rol runtime INSERT-only gestionado separadamente; su prueba QA no cambia
roles compartidos ni certifica cumplimiento/retención. Privacidad y despliegue
real permanecen pendientes.

Validación:849 pruebas backend sin skips,75 Node de telemetría,73 pruebas del
backoffice,checks de tipos/contratos y Chrome/PostgreSQL independiente. Verificados
inventario Next y captura técnica legacy. La ruta config existente de Next
anuncia 0.0.0.0:3100 como receptor en la topología proxy probada; este cambio de
backend no habilita su captura general. El frontend permanece intacto y se
registra la limitación.
Ver [SDD](../../docs/specs/telemetry-event-storage/spec.md),
[evidencia](../../docs/specs/telemetry-event-storage/implementation-status.md) y
[QA aislado](../../docs/specs/telemetry-event-storage/qa/README.es.md).

Activación local de2026-12-09:0014 aplicada en la base sintética existente y actualización sólo del backend. Lote mixto received7/stored5/rejected2,con tablas de negocio y otros servicios preservados; [evidencia](../../docs/specs/telemetry-event-storage/local-activation.md).

### Configuración histórica de captura

Los textos de captura siguientes conservan las fases anteriores. Las referencias
a sinks no persistentes,validación atómica y versiones antiguas son históricas;
el comportamiento vigente de almacenamiento/contrato es el descrito arriba.
Las reglas de autenticación,rotación,CORS,región y entrega best effort siguen
aplicando.

Existen `POST /telemetry/context` y `POST /telemetry/events`, autenticados. No se
introduce almacenamiento de eventos, migraciones, exportadores externos ni
instrumentación frontend. Sólo están habilitados los cinco tipos técnicos
frontend revisados; se rechazan hechos de negocio/worker aunque validen el JSON.
Los modelos se derivan de `app/telemetry/event-contract.json`, copia empaquetada
de la fuente única `docs/telemetry/event-schemas.json` (1.1.0). Actualizar ambos
a la vez y comprobar igualdad; la copia no es una fuente editable independiente.

Está deshabilitada por defecto. Configuración mediante el mecanismo de entrega
de secretos aprobado, sin versionar claves: `TELEMETRY_ENABLED`,
`TELEMETRY_PROCESSING_REGION` (US/UK), `TELEMETRY_USER_KEY`,
`TELEMETRY_SUBJECT_KEY`, `TELEMETRY_CLINIC_KEY`, `TELEMETRY_CONTEXT_KEY`,
`TELEMETRY_KEY_VERSION` (v1 por defecto), `TELEMETRY_CONTEXT_TTL_SECONDS`
(1..300; 300 por defecto). Las cuatro claves son distintas, de al menos 32 bytes
UTF-8, y diferentes de la clave JWT de login. Separarlas por entorno y región
es responsabilidad operativa; el servicio no crea ni distribuye secretos.
`TELEMETRY_ENDPOINT` es una referencia pública opcional del receptor para
consumidores de configuración; no modifica la ruta ni habilita reenvío backend.
Settings la carga; la aplicación sólo sirve `/telemetry/events` y no exporta.
Staging no exporta hasta incluirlo en el contrato aprobado.

Solicitar contexto con Bearer existente y cuerpo requerido `{"clinicId":null}`
para eventos generales, o UUID de clínica autorizada. El contexto firmado tiene
vínculos HMAC opacos, sin UUID operativo de usuario/clínica. Enviar el token en
`X-Telemetry-Context` junto con Bearer del mismo actor. Mantener credenciales e
identificadores en memoria frontend, nunca en logs. CORS local permite ese
header en los orígenes existentes del puerto 8080. El contexto general no usa
DB. El clínico reutiliza `referenceData:read`, lee maestros y rechaza clínicas
inactivas, inexistentes o de otra región. Al recibir revalida la clínica mediante
lectura de identidades y comparación de binding sin mapa persistido; medir su
coste antes de uso compartido.

Lotes de 1..20 eventos, límite de cuerpo real 48 KiB incluso sin Content-Length.
Validación atómica, sin reflejar payload en errores. HTTP 200 `{"received":N}`
significa validación, no persistencia. Logs sólo cantidad/tipos permitidos; no
se promete deduplicación durable. Header de contexto anterior válido permite
renovar sessionId; si expira o es inválido se rechaza. Sólo se acepta versión
actual de clave: rotación invalida contextos anteriores inmediatamente; no hay
gracia de claves previas ni renovación frontend implementada.

Pruebas aisladas sin DB de negocio:
`podman compose --profile test run --no-deps --build --rm -e DATABASE_URL= test uv run --no-sync pytest tests/test_telemetry.py tests/test_telemetry_context.py tests/test_telemetry_identity.py tests/test_status.py -q`.
Decisiones y trabajo frontend pendiente en `docs/specs/telemetry-event-capture/`.

La referencia TELEMETRY_ENDPOINT, si se configura, debe ser URL absoluta sin credenciales/query/fragment y path /telemetry/events; producción exige HTTPS. Referencia inválida deshabilita contexto sin cambiar la ruta ni reenviar eventos.

## Productores servidor de incidencias (opt-in)

Implementados `incident_created`, `incident_transitioned` y `incident_assigned` después del commit y antes del refresh. No emiten en rollback/conflicto/denegación. La auditoría persistente conserva su comportamiento.

Además de la configuración telemetry vigente, requieren `TELEMETRY_RESOURCE_KEY`: secreto servidor de mínimo 32 bytes, distinto de las cuatro claves telemetry y JWT, e independiente por región/entorno. Deriva subclaves HMAC separadas para incidentId/auditId; no exporta UUID originales ni texto de incidencias. Ausencia/configuración inválida deshabilita sólo este productor opcional. No se cambia `.env`.

La clínica se resuelve en sesión independiente de sólo lectura (máximo 16 tareas, timeout 100 ms). Región extranjera, clínica desconocida/inactiva o timeout descartan captura sin afectar el negocio. sessionId/requestId son null. Cola en memoria por proceso: 200 eventos/256 KiB, lotes hasta 20 o 10 segundos desde el primero, evento 2 KiB y cuerpo 48 KiB. Un consumidor, sink con timeout 1 segundo; errores descartan el lote sin reintentos locales. Lifespan limpia tareas/timers al cerrar. El sink local valida y registra cantidades/tipos, sin persistencia ni HTTP externo. Puede perder eventos por saturación/fallo/cierre; no garantiza entrega durable.

## Telemetría con backend compartido (arquitectura vigente)

Tecnología validó un frontend y un backend. Dejar `TELEMETRY_PROCESSING_REGION` sin definir o vacío para la configuración compartida. El modo anterior US/UK por instancia conserva compatibilidad, pero ya no es necesario. Clinic/Jurisdiction validada en servidor selecciona las claves regionales; no se confía en regiones ni claves declaradas por navegador. Ambas regiones usan las mismas rutas autenticadas y contrato público. El contexto firmado vincula región, actor y clínica y el receptor revalida ese ámbito.

Configurar cuatro claves generales (`TELEMETRY_USER_KEY`, `TELEMETRY_SUBJECT_KEY`, `TELEMETRY_CLINIC_KEY`, `TELEMETRY_CONTEXT_KEY`) y `TELEMETRY_US_{USER,SUBJECT,CLINIC,CONTEXT,RESOURCE}_KEY`, más sus equivalentes `TELEMETRY_UK_*`. Generar cada una por separado con `openssl rand -hex 32`; las14 deben ser distintas entre sí y de JWT. Los generales mantienen null y claves propias. RESOURCE regional habilita productores de incidencias; `TELEMETRY_RESOURCE_KEY` anterior sólo aplica a compatibilidad de región fija.

`TELEMETRY_ENDPOINT`, `TELEMETRY_US_ENDPOINT` y `TELEMETRY_UK_ENDPOINT` son referencias opcionales, no forwarding habilitado. La selección de contexto copia internamente la referencia regional. Los lotes locales de servidor mantienen separados región/clínica y el sink sólo valida/registra cantidades. No se añade exportación ni almacenamiento externo. Ubicación del despliegue/retención pendientes de Cumplimiento. `.env.example` raíz enumera todos los ajustes; Compose ahora inyecta las variables telemetry sólo al backend. Pruebas: `tests/test_telemetry_shared.py`; las pruebas PostgreSQL requieren base sintética aislada telemetry_validation.

## Telemetría de lectura de auditoría (alcance acotado)

El servidor emite audit_accessed después del último fragmento de una respuesta2xx satisfactoria de GET /incidents/{incident_id}/audit y de GET /management/audit-events sólo con resource_type=clinics y resource_id de clínica. Se conservan permisos audit:read y proyecciones existentes. Consultas globales u otros recursos no inventan clínica. Respuestas fallidas/denegadas/incompletas no emiten.

El productor resuelve/revalida clínica por separado y elige claves US/UK. Comparte ciclo de vida opcional de incidentes, límite16 tareas, timeout y cola regional20/10. Sin configuración del productor de incidentes también se deshabilita esta captura. Properties sólo jurisdiction/environment/surface; sin snapshots, texto ni IDs operativos. sessionId/requestId siguen null. Clínica inactiva/desconocida descarta captura sin afectar lecturas. El receptor browser sigue rechazando audit_accessed; sólo el sink interno lo admite. Entrega en memoria de mejor esfuerzo. Pruebas: tests/test_telemetry_audit.py; integración DB sólo en telemetry_validation sintética aislada. No activa producción.

## Telemetría de mutaciones de clínicas

management_mutation_completed se captura tras commit y antes de refresh, sólo al crear, actualizar, activar o desactivar clínicas. La auditoría persistida determina la jurisdicción: after_data al crear, before_data en las otras acciones. US→UK emite una vez en US; acciones posteriores usan UK. Una referencia histórica inactiva sirve sólo para clasificación; resolve_clinic conserva sus controles. Snapshot inválido se descarta sin fallback.

Comparte productor opcional, cuotas y cola20/10 existentes. userId y auditId usan HMAC regional exclusivamente servidor; no exporta snapshots, texto ni UUID operativos. Rollback, conflicto, denegación y PATCH vacío no emiten; fallos de captura no afectan negocio. El browser no puede enviar este hecho. Pruebas: tests/test_telemetry_management.py, integración sólo en PostgreSQL sintético telemetry_validation. Sin persistencia/forwarding adicional ni aprobación de producción.

## Finalización HTTP de lecturas de incidencias

api_request_completed se emite tras el cuerpo final enviado de GET detalle, history, assignment-history y audit de una incidencia autorizada. Properties cerradas: jurisdicción clínica revalidada, environment, route=incidents, statusCode y duración monotónica en ms desde entrada al middleware hasta envío final, excluyendo preparación posterior. requestId UUID exclusivamente interno, sin cabecera nueva ni valor del cliente; userId HMAC regional, sessionId null. /audit conserva además audit_accessed independiente.

Respuesta incompleta, actor/clínica ausente, rutas generales y /telemetry no emiten. Un error HTTP manejado con descriptor autorizado puede emitir su estado real. Captura/sink fallidos no afectan respuesta. Reutiliza límites16/100ms y cola20/10 opcional; entrega no durable. Pruebas test_telemetry_request.py, DB sólo sintética telemetry_validation. No amplía permisos, contrato1.1.0 ni producción.

## Contrato vigente de telemetría1.2.0

El catálogo permite jurisdicción null genuina en nueve tipos técnicos generales de servidor (autenticación, autorización, finalización API, caché, salud, integridad y diagnósticos). Con los cinco tipos browser previos son14 nullable;25 siguen exigiendo US/UK. Fallo de resolución clínica nunca cae a null. Admisión de productores separada: ingreso browser conserva sólo cinco tipos. Esta revisión no añade productores. Contexto/cuerpo usan1.2.0; payload1.1.0 falla validación, por lo que API/frontend se actualizan coordinadamente. Sin claves nuevas ni despliegue local. Detalles: docs/specs/telemetry-event-capture/general-technical-scope.md.

## Telemetría de autenticación y capacidades

La dependencia marca authentication_succeeded tras verificar el JWT: una captura por credencial vigente y proceso, no por petición ni login SSO. Deduplicación sólo en memoria mediante HMAC interno de propósito propio y expiry, máximo1024 sin evicción de vigentes. Reserva al aceptar en cola; fallo posterior puede perder el hecho, reinicio/múltiples procesos pueden repetirlo. Nunca guarda el token.

authentication_failed emite missing/invalid/expired con userId=null; authorization_denied sólo para rechazo de require_capability, con operación allowlist y actor HMAC general. Todos llevan jurisdiction=null y se capturan tras respuesta final enviada, sin cambiar errores o permisos. requestId interno compartido con finalización HTTP; /telemetry excluida, sin cabecera pública. Políticas de área/jurisdicción no instrumentadas. Comparte productor/cola opcional existente y sus claves, sin nuevos ajustes ni DB para captura general. Pruebas test_telemetry_security.py; integración sólo telemetry_validation sintética. Sin aprobación de producción.

## Salud bajo demanda y contadores de caché

service_health_checked observa sólo las llamadas existentes a /health y /status tras el cuerpo final enviado, con check liveness/database y outcome ok/failed/timeout. Conserva200/503, SELECT1 y manejo de errores; no agrega sonda ni timeout. userId/sessionId/jurisdiction null, requestId interno compartido y duración monotónica de finalización middleware. Fallo de envío o captura no altera el chequeo.

catalog_cache_observed corta cada300s los contadores hits/misses/bypasses de la caché compartida por proceso, sin reiniciarlos ni leer claves/contenido. Exporta diferencias y windowSeconds del intervalo observado. Baseline inicial excluye operaciones previas; contador inválido/disminuido descarta y rebasa, cola rechazada avanza baseline, cierre pierde ventana parcial. Hit ratio=hits/(hits+misses), denominador0 no disponible; bypasses separado. Sampler opcional único, arranque idempotente y cierre cancelado/esperado. Eventos anónimos/null, cola20/10 existente sin entrega durable. Pruebas test_telemetry_health_cache.py y test_caching.py; integración DB sólo sintética telemetry_validation.

## Diagnósticos independientes de telemetría

telemetry_contract_rejected observa rechazos de esquema del receptor sólo tras completar la respuesta422, o eventos inválidos de la cola normal de servidor. Emite ámbito general/null anónimo sin leer campos rechazados. Conserva respuestas401/403/413/503 y admisión browser. requestId interno sólo para respuesta de ingreso completada.

telemetry_delivery_failed captura saturación de cola normal con jurisdicción validada, o un resultado terminal timeout/unavailable por lote validado. Cola diagnóstica opcional separada y sink validador de cantidad/tipos evitan recursión cuando cualquiera falla. Ambos conservan lotes20/10,200 eventos/256KiB incluyendo vuelo,2KiB por evento,48KiB por cuerpo y un intento de sink1s; sin reintentos, persistencia o forwarding. Fallo diagnóstico sólo afecta contabilidad local; cancelación/cierre no emite fallo. Pruebas test_telemetry_diagnostics.py; integración DB sólo telemetry_validation sintética. Sin activación de producción.

## Integridad del contrato al arrancar

data_integrity_checked se ejecuta una vez por productor opcional válido al iniciar el lifespan de la API, con check=event_contract. Lectura acotada128KiB: rechaza JSON inválido/duplicado y compara contrato empaquetado con catálogo/versión/discriminador cargados y esquemas de modelos regenerados. Acepta orden equivalente de objetos JSON. Emite jurisdiction/userId/sessionId/requestId=null y outcome=ok/failed por cola normal de servidor, sin acceso DB ni análisis de datos clínicos.

Telemetría deshabilitada/inválida omite chequeo; productor vivo no repite intento. Fallo o captura rechazada no impide arrancar API; entrega best effort. Verifica coherencia interna paquete/runtime, no firma del artefacto, sincronización frontend, referencias ni cobertura histórica. Contrato que impide importar puede bloquear API antes de observar. Pruebas test_telemetry_integrity.py y regresiones lifespan en telemetry_validation sintética. Sin nuevas claves, endpoints, despliegue o activación de producción.

## Admisión de diagnósticos browser

POST /telemetry/events admite además telemetry_contract_rejected y telemetry_delivery_failed sólo con producer=frontend, jurisdiction/requestId=null y contexto general firmado. Conserva comprobaciones Bearer/session/user-HMAC/environment. Rechaza contexto clínico y afirmaciones api/worker. Los cinco tipos browser ordinarios mantienen allowlist separada; hechos internos servidor siguen inaccesibles al navegador. Sin cambio de esquema/versión públicos. Pruebas test_telemetry_frontend_diagnostics.py; reserva y no recursión frontend en README compartido. Sin despliegue local de este lote.

## Evidencia de activación local conjunta

El2026-11-01 terminó la reconstrucción autorizada backend/backoffice sin db-init ni inicialización DB. API health/status200, contrato1.2.0 e integridadok. Chrome verificó lectura de incidencias y cuatro catálogos Management con credenciales sintéticas. Módulo browser real envió20 eventos de navegación,21 diagnósticos de esquema y uno de entrega (403 simulado sólo en adaptador experimental); envíos reales200. Buffers cerrados vacíos, sin exportar claves; pestañas de prueba cerradas. Detalles docs/specs/telemetry-event-capture/local-activation-validation.md. Sólo prototipo local, sin producción ni cobertura completa.

## Inventario por clínica

El módulo sintético aprobado incorpora stock por clínica y lectura regional por país,
presentaciones enteras, movimientos con lotes, conteos físicos, compensaciones y
reorden obligatorio. El stock se deriva exclusivamente de movimientos. Consulta
[inventario](app/inventory/README.es.md) para permisos, contratos API, seguridad de
migraciones y pruebas aisladas. No incluye UI ni activación en producción.


## Inventory telemetry / Telemetría de inventario — 2026-11-02

La captura opcional servidor observa movimientos HTTP in/out/adjust confirmados. Revalida actor persistido, permisos de inventario, alcance clínico y país histórico en sesión independiente. Los identificadores HMAC regionales separados por propósito excluyen UUID operativos, cantidades, razones y snapshots. Un rollback no emite; un fallo de captura conserva la respuesta. Compensaciones y llamadas directas al servicio/demo quedan fuera. El navegador no puede afirmar estos hechos. Entrega efímera de mejor esfuerzo; sin activación productiva. Véase [alcance y validación](../../docs/specs/telemetry-event-capture/inventory-producers.md).


## Inventory validation telemetry — 2026-11-02

El productor opcional inventory_validation_failed captura rechazos tipados de movimientos: falta de configuración de reorden (reference), lotes incompatibles/ausentes (lot), presentación pack inexistente (unit) y stock insuficiente. Sólo intenta captura después del rollback. Revalida permisos del actor, alcance clínico y país activo en sesión independiente; un contexto inválido no cae a ámbito general. El payload sólo incluye operationId HMAC regional, reasonCode de allowlist y jurisdiction/environment. Errores de esquema y otros errores HTTP no emiten. Conserva status/detail, auditoría de denegaciones y rechazo browser. Véase [lote de validaciones](../../docs/specs/telemetry-event-capture/inventory-validation-producer.md).


## Inventory view telemetry — 2026-11-02

El productor opcional inventory_viewed observa consultas completadas de stock, histórico de movimientos y reorden con clínica explícita. Emite una vez tras el envío final satisfactorio HTTP, incluidos resultados vacíos autorizados. Revalida permisos de lectura, alcance clínico y país activo en sesión independiente; properties sólo incluye jurisdiction/environment/view y la identidad usa HMAC regional. Respuestas fallidas/incompletas no capturan. Lecturas globales/sin filtro y catálogo items quedan fuera; el histórico inactivo conserva su política de respuesta, pero no captura. El navegador no puede afirmar estos hechos. Véase [alcance de lecturas](../../docs/specs/telemetry-event-capture/inventory-view-producer.md).


## Inventory UI-flow telemetry — 2026-11-02

La telemetría sintética de flujos UI añade POST /telemetry/inventory-flow con request cerrado (action, clinicId, itemId, direction/flowToken opcionales). Selección exige stock:read; inicio exige movement:write y configuración de artículo/clínica. Revalida recursos activos y alcance. El servidor emite flowId HMAC regional y credencial firmada vinculada a actor/clínica/artículo/dirección, caducada en máximo300s y limitada por Bearer sin extensión. Los gestos declarados usan la cola interna; POST /telemetry/events sigue rechazando estos tipos. La credencial no es una operación de stock ni prueba de clic humano. Sin persistencia ni dedup durable. Next captura clics confiables en enlaces de stock y primera interacción en campos de movimiento con memoria de sesión acotada, sin bloquear negocio. Véase [lote UI-flow](../../docs/specs/telemetry-event-capture/inventory-ui-flow-producers.md).


## Comparable threshold episodes — 2026-11-02

Los episodios comparables de reorden siguen movimientos HTTP y compensaciones sobre stock agregado de artículo/clínica. Activación >=→< punto de reorden; cierre <→>= con el mismo episodio conocido y umbral sin cambios. Igualdad está despejada; lecturas por lote, conteos delta cero y configuración no emiten cruces. La nueva migración0012 crea estado interno y transiciones append-only sin backfill. El seguimiento usa savepoint y locks existentes; un fallo ordinario omite captura conservando el movimiento. Eventos post-commit HMAC regionales no exportan cantidades ni UUID operativos. Estado persistente no garantiza entrega. Posiciones legacy bajas y umbrales cambiados no reciben cierres ficticios; retención/disposición y revisión de Cumplimiento siguen pendientes. Véase [lote de episodios](../../docs/specs/telemetry-event-capture/inventory-threshold-producers.md).


## Rechazo de escritura directa de stock — 2026-11-03

El productor opcional stock_direct_update_rejected reconoce únicamente el campo JSON superior stock rechazado como extra_forbidden en POST de movimientos y configuración artículo/clínica. Conserva el error HTTP422 original. Revalida artículo/clínica/país activos, permiso y scope antes de encolar channel=api y operationId HMAC regional; no exporta stock, body ni errores. quantity/counts legítimos no se consideran escrituras directas. CRUD global sin clínica, aliases y SQL externo siguen sin detector. Captura best effort, sin tablas nuevas ni cambios de política. Véase el lote en docs/specs/telemetry-event-capture/inventory-direct-stock-producer.md; revisión de Cumplimiento pendiente.


## Abandono de flujos de inventario — 2026-11-03

order_abandoned sigue flujos UI persistidos por selección/inicio. Actividad y confirmación autenticadas actualizan etapas sin ampliar la credencial300s; el procesador interno revisa hasta100 filas cada60s y cierra abiertos con≥30min de inactividad del servidor. Un movimiento in/out puede aportar X-Inventory-Flow-Id: sólo el vínculo exacto de actor/artículo/clínica/dirección/pais pasa a completed; otros abiertos coincidentes pasan a uncertain y no emiten abandono. Savepoints y una disposición conservadora separan fallos ordinarios de seguimiento del negocio. Sin cantidades, razones, tokens ni formularios en la tabla/eventos. Migración0013 crea sólo inventory_telemetry_flow. Retención/disposición y revisión de Cumplimiento pendientes; estado durable no implica entrega durable. Véase docs/specs/telemetry-event-capture/inventory-abandonment-producer.md para brechas y evidencia.


## Conciliación de proyección — 2026-11-03

POST /inventory/items/{item_id}/clinics/{clinic_id}/reconciliation (lot_id opcional, sin body) exige audit:read y stock:read existentes. El auditor compara service.stock con suma independiente de deltas en la misma transacción REPEATABLE READ READ ONLY, acotada a10000 movimientos/1s. Resultado matched/mismatched/inconclusive, sin cantidades. Historial legado/país no comparable, límite o timeout no emiten fallo. Sólo mismatch completo intenta inventory_reconciliation_failed con HMAC regional checkId y check=stock_projection; el productor revalida contexto y puede descartar. telemetryAccepted indica admisión a preparación, no entrega. Sin reparaciones, tablas nuevas o interfaz. No acredita inventario físico. Evidencia y límites: docs/specs/telemetry-event-capture/inventory-reconciliation-producer.md; revisión de Cumplimiento pendiente.


## Finalización de peticiones generales — 2026-11-03

api_request_completed observa /health y /status sólo tras enviar el último body correctamente, incluyendo status503. Contexto genuinamente general: jurisdiction/userId/sessionId null; requestId interno del servidor compartido con el evento independiente service_health_checked. Duración monotónica desde entrada ASGI; no cuerpo/URL/token/identidad/IP o cabecera de correlación del cliente. Captura best effort, sin cambios HTTP ni sondeos nuevos. Otras rutas permanecen fuera de este incremento; véase docs/specs/telemetry-event-capture/general-request-completion-producer.md.


## Finalización de lecturas de catálogos — 2026-11-03

api_request_completed observa GET de catálogos activos autorizado con catalog:read, tanto hit como miss, sólo después de enviar completamente la respuesta. route=catalogs y jurisdiction=null; userId usa HMAC general independiente, sessionId=null y requestId UUID interno. Sin nombres/valores/UUID de catálogo, URL, query o tokens. Configuración regional única sin keyring general acreditado descarta esta captura; no altera la lectura. Los401/403/404 permanecen fuera de este lote. Contratos, caché y permisos intactos; captura best effort. Evidencia: docs/specs/telemetry-event-capture/catalog-request-completion-producer.md.


## Cierre acotado de telemetría — 2026-11-03

Contrato vigente 1.3.0: 39 tipos, 14 nullable. Auditoría de inventario con clínica explícita emite `audit_accessed`, `surface=inventory`, sólo servidor y después de respuesta 2xx completa. Revalida clínica/país activos, scope auditor e historia comparable; descarta historia desconocida/mixta sin alterar respuestas. API y consumidores requieren actualización conjunta: 1.2.0 se rechaza. Alcance sintético autorizado validado técnicamente: 31 tipos instrumentados parcialmente y 8 sin productores. Cobertura integral, entrega durable/retención y Cumplimiento pendientes. Véase `docs/specs/telemetry-event-capture/inventory-audit-and-close.md`; las versiones/matrices anteriores son históricas.


## Validación integrada vigente

El proyecto Compose por defecto conserva el volumen verificado `healthcore-inventory-validation_mvp-postgres-data`. Usar otro proyecto y base para pruebas aisladas; no ejecutar la suite completa contra el volumen compartido existente. `.env.example` de raíz describe el stack integrado; `env.example` local es sólo para la configuración histórica de incidencias. Uvicorn nativo conserva el puerto8000 por defecto. Alcance, autorizaciones y evidencia: [informe](../../docs/specs/monorepo-architecture-restoration/current-validation-report.md).
# Consultas educativas de conocimiento

POST `/knowledge/query` recibe sólo `{ "question": "..." }` y devuelve sólo
`{ "answer": "..." }`. Autentica Actors firmados antes de llamar al pipeline:
admin, technology o responsibleArea del área patientAccess existente. Los demás
permisos se conservan. Exclusivo de desarrollo/pruebas sintéticas, sin aprobación
asistencial o de producción.

El único pipeline es el paquete local instalado con uv en `data/pipelines/knowledge`.
Los builds backend/db-init/test usan contexto raíz y el mismo Dockerfile de API,
con copia selectiva y exclusión de secretos. `RAG_ENABLED=false` por defecto;
el arranque no indexa. Qdrant y el CLI de indexación se ejecutan explícitamente,
sin borrar volúmenes. Se utilizan las cuatro variables originales de modelos
del .env raíz, modelos separados y claves sin fallback. Backend sólo recibe la
clave Qdrant de lectura; el indexer necesita una clave operadora distinta.

Pregunta máxima 512 caracteres, admisión de políticas con rechazo de marcadores
sensibles/intención clínica, errores sanitizados y caché private/no-store.
Un worker síncrono por proceso fuera de ASGI, con respuesta acotada a 9s por
debajo de proxy 10s/browser 15s; no libera capacidad hasta terminar si hay timeout.
Respuestas de modelos limitadas por bytes/deadline y citas contrastadas. Sin
historial ni telemetría de contenido. La detección no es universal: sólo políticas
educativas. [Autorización](../../docs/specs/rag-knowledge-base/educational-scope-authorization.md)
y [evidencia por fases](../../docs/specs/rag-knowledge-base/implementation-status.md).

## Operación y readiness del RAG — 2026-11-29

[Diseño](../../docs/rag/rag-design.md) y [guía del paquete](../../data/pipelines/knowledge/README.es.md)
detallan IDs exactos,dimensión1024/Cosine/umbral0.42578167,indexación explícita,
evaluación y recuperación. Cuatro variables de modelos originales intactas.
RAG_ENABLED=false sigue como valor local por defecto; no se hace rollout.
Antes de consultar en el ejercicio,habilitar explícitamente y verificar corpus
aprobado,clave read-only,colección/perfil y pointer publicado. Startup no arregla
el índice.503 significa disabled/unready/proveedor/capacidad/deadline; nunca
inventar evidencia o recrear una colección para evitar el error.

Rutas de API nativa absolutas si se ejecuta en services/central-api; las del
.env raíz son relativas al monorepo. Ajustar RAG_CORPUS_DIR,RAG_INDEX_STATE_DIR
y RAG_TLS_CA_FILE en el entorno del proceso. Servidor recibe cuatro variables
originales y clave Qdrant de lectura; excluir RAG_QDRANT_INDEX_API_KEY. Launcher
que cargue .env raíz debe quitarla antes de iniciar el proceso hijo API.
Compose ya la omite y monta corpus/state/CA en sólo lectura. API nativa también
necesita DATABASE_URL accesible y sintético para probes de sesión/catálogos;
macOS no resuelve automáticamente el hostname db de Compose. No usar bases
compartidas para tests ni cambiar silenciosamente credenciales originales.

Operador/lectores deben compartir kernel/filesystem local para flock. No indexar
concurrentemente desde macOS mientras lectores están en VM Podman; parar lectores
o usar mismo dominio. Capacidad1 por proceso API; timeout mantiene slot hasta
terminar trabajo síncrono. /health prueba liveness de API,no readiness del índice
ni proveedor.

Feedback humano G07 señaló falta de identificación de Documento A y de regla
para exactamente24h: abstención esperada,sin nueva política ni modificación de
originales. Telemetría de39tipos sigue independiente; corrección autorizada del
test de integración preserva auditoría de producción. [Entrega](../../docs/specs/rag-knowledge-base/implementation-status.md)
registra verificaciones técnicas y sign-off humano pendiente. Sin uso clínico,
aprobación real de Cumplimiento,commit,PR ni despliegue implícitos.


## Contadores de telemetría — incremento HTTP autorizado

POST /telemetry/events devuelve HTTP200 exactamente con received, stored y rejected después delcommit. Son enteros no negativos yreceived=stored+rejected. Los inválidos se rechazan individualmente; fallo de persistencia sigue503. El contrato de eventos,tablaPostgreSQL yrecibos decolas internas no cambian.

El cliente compartido acepta ACKlegacyreceived yeltrescampos durante transición, valida claves/cuentas yfinaliza ellotemixto procesado sinreintentar eventosalmacenados. Actualizar/recargarclientes antesdeactivar elbackend. OpenAPIrespuesta ytiposgeneradosactualizados;modelo original/schemaVersionintactos. Estaadaptaciónfrontendexpresamenteautorizada sustituye larestricciónanterior sólo para esteincremento.

## Reconciliación de telemetría y reporte técnico

`POST /telemetry/events` conserva autenticación y aceptación parcial. La nueva
migración `0015_telemetry_ingestion` añade un registro auxiliar de identidad sin
alterar las ocho columnas ni los tres índices de `telemetry_events`. Un reintento
con igual `eventId` y proyección confirma almacenamiento sin crear otra fila;
un contenido conflictivo se rechaza individualmente. `stored` cuenta elementos
confirmados duraderos, incluidos reintentos idénticos; `received=stored+rejected`.
Cada lote hace como máximo un INSERT multirow en la tabla de eventos. La recepción
se conserva en UTC; los históricos adoptados mantienen recepción desconocida/NULL.
No se borran copias históricas: el reporte cuenta las idénticas una vez y falla
con seguridad ante identidades históricas conflictivas.

`GET /telemetry/report` admite roles existentes admin/technology sólo en
development/test y consulta eventos técnicos generales (jurisdicción NULL) del
mismo entorno. No concede acceso clínico ni regional. start_date/end_date ISO8601
requieren zona horaria; por defecto últimos siete días, inicio inclusivo y fin
exclusivo UTC. Devuelve period.from/to y events_per_day (cantidad por día/tipo),
error_rate_by_type (errores/observaciones por día/tipo: status API>=400, errores
de aplicación, salud fallida/timeout o level=error) y api_latency_per_day (media
durationMs por día/ruta, descartando dimensiones nulas). Sin datos devuelve listas
vacías. Las tres funciones independientes de Pandas viven en el paquete vigente
app/telemetry/analysis.py, equivalente arquitectónico de la ruta histórica del
ejercicio services/telemetry/analysis.py. Caché por proceso TTL60s, máximo128
ventanas; los defaults reutilizan el periodo hasta caducar. Puede haber60s de retraso.

Aplicar migraciones y sincronizar dependencias con uv. El rol DB de ejecución
necesita SELECT/INSERT en eventos y registro auxiliar; no UPDATE/DELETE. Sin
permisos devuelve503; no se han cambiado grants reales ni despliegue. Pandas
está bloqueado con uv. Pruebas PostgreSQL sintéticas reproducibles y límites:
[QA de remediación](../../docs/specs/telemetry-remediation/qa/README.es.md).
Siguen pendientes eventos canónicos de negocio, fuentes de coste/departamento/
caducidad y gobernanza de acceso regional/real; no autoriza piloto ni producción.

## Fuentes canónicas de suministros (continuación aprobada)

Aplicar0016 tras0015 para categoría/caducidad, lotes y snapshots de coste exacto/
departamento/proveedor. Cinco eventos canónicos servidor1.4.0 se producen desde
operaciones reales; modelos browser1.3.0 intactos. Fórmulas, ventanas y límites
legacy en README bilingüe de Inventory. POST /telemetry/events vacío autenticado
devuelve200 con0/0/0 y sin INSERT: corrección aditiva aprobada del contrato.
# Conciliación de fuentes de sólo lectura

`app.telemetry.source_coverage.source_coverage` es un diagnóstico sintético interno,
sin endpoint HTTP ni reparación. Una sesión nueva compara hechos de inventario con
capturas canónicas en un snapshot regional PostgreSQL de sólo lectura. Informa de
ausencias, duplicados, diferencias, receipt desconocido y campos legacy incompletos.
La completitud global sigue `UNPROVEN`: intentos rechazados y observaciones de caducidad
no tienen un denominador durable independiente. Véase la revisión de fuentes de la remediación.

## Outbox transaccional — incremento sintético aprobado

Con telemetría habilitada para el país de la clínica en development/test, movimientos
y activaciones de umbral guardan su evento en telemetry_supply_outbox dentro de la
misma transacción. Un fallo de captura devuelve503 saneado y revierte la transacción.
Observar umbrales es obligatorio en ese ámbito; las llamadas legacy opcionales
conservan su savepoint aislado. Sin telemetría o fuera del país configurado, no se
reclama esa garantía de captura.

El lifecycle de la API retoma pendientes cada segundo, hasta20 registros vencidos por
país con SKIP LOCKED. Marca entrega sólo tras ACK durable del ledger; fallos de storage
o conflicto conservan payload y backoff limitado. Un reinicio no necesita el actor
original ni una cola en memoria. Perder la señal postcommit no pierde el hecho.
Las proyecciones monetarias se normalizan a seis decimales como los snapshotsNUMERIC.

Cubre entradas/salidas/stock-threshold; caducidades e intentos rechazados siguen
best-effort y no prueban completitudglobal. Sin backfill, endpoint nuevo, ETL ni
aprobación clínica real. Deduplicar capturas no convierte POST de negocio en idempotente.
Plan y evidencia en docs/specs/telemetry-remediation/outbox-plan.md desde la raíz.

## Caducidades e intentos rechazados durables

Los cinco tipos canónicos usan outbox en la captura regional sintética habilitada.
El intento reconocido de stock de primer nivel en POSTmovements/configuration se
reautoriza con catálogo/clínica/país activos antes de registrarlo; sin autorización
no crea hecho. Se guarda antes de422; si falla la captura devuelve503 saneado.
No conserva valorstock, cuerpo, motivo ni actor en elpayload.

Flag0..30dUTC, stockpositivo, fecha de lote sobreartículo y primer flag porproducto
/lote/clínica/mes. Se captura con movimientos, lecturas autorizadas, cambios de fecha
en transacción de catálogo y escaneo periódico. Se adoptan primeras observaciones
históricas reales sin alterarlas; historial desconocido/otro país o loteausente se excluye.

El lifecycle procesa100 candidatos porpágina regional, confirma cursor con susflags
y espera60s al completar una pasada. Publicación20/ledgerACK/reintentos permanece.
Checkpoint no certifica completitud mensual. Sin flagsretrospectivos, endpoint/dependencia,
modificación de stock, activación compartida ni firmareal deCumplimiento. Calendario y
gobernanza pendientes; plan en docs/specs/telemetry-remediation/observations-plan.md.

## Resiliencia del Business Performance Pipeline

El incremento sintético autorizado añade la migración0026 para diagnósticos
secundarios y reutiliza Prefect en el despacho manual durable. DTOmensuales,
políticas de seguridad y Parte3 se conservan. CLIraíz, caché regional persistente
y evaluación opcional: ver
[pipeline de datos](../../data/pipelines/business_performance/README.es.md).
Las migraciones sólo se aplican en entornos autorizados; esta entrega valida
almacenamiento nuevo exclusivamente en PostgreSQL sintético desechable.

## Experimento offline de ventas

El experimento de ventas usa este entorno uv existente; su código permanece en data/pipelines/sales_forecast, sin integración de API o base de datos. Las dependencias ML autorizadas y herramientas Jupyter de desarrollo están en el lock de este proyecto. Comandos y límites en [README del pipeline](../../data/pipelines/sales_forecast/README.es.md).
