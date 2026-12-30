## Arranque local por defecto con RAG — 2026-11-29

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

## Compose local unificado

`docker-compose.yaml` es la única configuración activa; no requiere override para Next.js. El proyecto por defecto es `healthcore-inventory-validation`, que conserva su volumen de base de datos. Web: http://localhost:3000; backoffice Next.js: http://localhost:3001/next; API: http://localhost:8080/docs. Nginx redirige la raíz del backoffice a Next.js y conserva el legado en `/index.html` y `/management/`. Ambas aplicaciones Next.js usan la API interna `http://backend:8000`. Inventario está disponible en `/next/inventory`.

Los puertos se leen de .env: API_PORT=8080, FRONTEND_PORT=3000, BACKOFFICE_PORT=3001. BACKEND_URL=http://backend:8000 es interno; BACKOFFICE_URL=http://localhost:3001/next es público. Reiniciar desde la raíz del repositorio con:

```sh
podman compose -f docker-compose.yaml up --build -d
```

Para una instancia nueva, proporcionar valores de entorno aprobados; nunca copiar secretos a la documentación. No borrar volúmenes de base de datos.

El volumen existente es `healthcore-inventory-validation_mvp-postgres-data`; su identidad depende del nombre del proyecto y del volumen. Otro `-p` crea un stack y volumen independientes. Verificar el volumen previsto antes de iniciar `db-init`. `BACKOFFICE_URL` debe ser la URL base `/next`, sin sufijo de pantalla. El archivo `.yaml` y la integración Next.js por defecto son excepciones expresamente autorizadas a las instrucciones históricas `.yml`, que se conservan. Validación vigente: [informe](../../docs/specs/monorepo-architecture-restoration/current-validation-report.md).

# HealthCore backoffice — migración progresiva a Next.js

Prototipo interno pre-MVP para desarrollo sintético aislado. Las aplicaciones nativas de `operational-incidents/` y `management/` siguen disponibles. Esta entrega no autoriza piloto ni producción.

## Instalación y ejecución

Requiere Node 24 y pnpm 10.18.3; usa Next 16.4.5, React 19.3.1 y TypeScript estricto. Ejecuta desde esta carpeta:

```sh
pnpm install --frozen-lockfile
APP_ENVIRONMENT=test BACKEND_URL=http://127.0.0.1:8000 pnpm dev
pnpm types:check
pnpm typecheck
pnpm test
pnpm build
APP_ENVIRONMENT=test BACKEND_URL=http://127.0.0.1:8000 pnpm start
```

Abre `http://127.0.0.1:3100/next`. El arranque copia assets generados al standalone; `HOSTNAME` y `PORT` permiten ajustar la escucha. Build/dev desactivan la telemetría del proveedor Next. La telemetría empresarial es independiente y opt-in (`TELEMETRY_ENABLED=false` por defecto).

## Rutas y permisos

| Ruta después de `/next` | Comportamiento |
| --- | --- |
| `/management/catalogs`, `/management/reference-data`, `/management/audit` | Consultas existentes, sólo lectura |
| `/summary`, `/incidents`, `/incidents/new`, `/incidents/[id]` | Métricas, filtros/página en URL, alta, edición, cambios auditados de estado/área e historia parcial |
| `/inventory` | Resumen parcial de la primera página; sin totales globales |
| `/inventory/items`, `/inventory/items/[id]` | NEW UI: catálogo, lotes, stock/historia clínicos y acciones autorizadas |
| `/inventory/stock`, `/inventory/reorder`, `/inventory/audit` | NEW UI: stock, reorden, auditoría y denegaciones dentro del ámbito |

Introduce un JWT sintético existente. El campo se limpia al conectar y el token/datos sólo viven en memoria; desconexión, 401 o recarga borran la sesión. Los claims decodificados controlan presentación; la API Python valida firma y permisos. El proxy usa `BACKEND_URL` fijo del servidor, allowlist OpenAPI revisada, body limitado, sin cookies y respuestas private/no-store. Rechaza entornos distintos de `development`/`test`; no expone `/auth/tokens`.

Incidencias conserva admin/technology/responsibleArea/compliance/direction. Direction sólo consulta resúmenes; responsibleArea edita título/descripcion en su área; sólo admin reasigna. Los cinco roles Inventory son independientes: inventoryAdmin escribe catálogo/lotes sin stock; operator registra in/out de sus clínicas; manager añade configuración, conteo y compensación; regional lee sus jurisdicciones; auditor consulta stock/auditoría dentro del país histórico autorizado. Ningún control concede permisos backend.

Los roles clínicos seleccionan UUID de clínicas asignadas; las consultas regionales e históricas conservan UUID validado por API. Los lotes se seleccionan por código de la lista paginada del artículo. La API actual no ofrece lookup nominal de clínicas para esos roles, GET configuración ni totales de listas. Siguiente sigue disponible en páginas cortas. El stock lo calcula la API. Las escrituras no reintentan automáticamente ni actualizan saldos optimistas; un resultado incierto exige consultar datos/historial y reconocer la verificación. No se persisten borradores ni datos de pacientes. Usa sólo texto operativo sintético.

## Convivencia local y preparación de rollback

El stack por defecto incorpora Next.js; se conservan los archivos de las aplicaciones estáticas. `../../docker-compose.yaml` integra Next.js y el proxy Nginx por defecto. Abrir http://localhost:3001/next; la raíz redirige allí. No requiere overrides. Revisa su combinación con variables ficticias y `--env-file /dev/null`; úsalo únicamente contra backend sintético aislado. Arrancar/desplegar un stack compartido requiere autorización separada.

Nginx redirige `/` a `/next` y conserva `/index.html` y `/management/`, reenvía `/next` y `/next/`, y alias `/api-core/` al handler de contratos revisados. Conserva las rutas receptoras de telemetría. La web pública y su historial React permanecen en `/uis/website`; el enlace del shell apunta a esa ruta local existente y cambiar de aplicación exige reconectar.

Rollback significa restaurar plantilla Nginx original y desactivar el servicio Next.js conservando API/esquema. Nunca eliminar volúmenes ni revertir migraciones. Inventory no tiene UI anterior: desactivar nuevas rutas no equivale a fallback legado. Activación, retirada, autenticación real, revisión de Cumplimiento/Gobierno del Dato y presupuestos de rendimiento siguen siendo gates separados.

## Validación sintética reproducible

`scripts/validation-api.py` usa el virtualenv de pruebas backend, `pgserver`, PostgreSQL temporal nuevo, seeds sintéticos y una clave JWT aleatoria sólo en el proceso. Aplica migraciones existentes únicamente a esa BD aislada y escucha en 18190; no lee `.env`. Ctrl-C lo detiene. Si falta tooling, instálalo en un entorno Python temporal; no apuntes la suite a datos compartidos.

Compila/arranca Next contra esa API fixture en loopback y, con Chrome instalado, ejecuta:

```sh
HC_SYNTHETIC_TESTS=1 BACKOFFICE_TEST_URL=http://127.0.0.1:3100 BACKOFFICE_TEST_API=http://127.0.0.1:18190 pnpm test:e2e
node --test operational-incidents/telemetry/tests/*.test.mjs
```

La suite exige opt-in y loopback. Prueba permisos API reales, denegaciones por ámbito, compensación única, sesión en memoria, resultado incierto y accesibilidad automática a 320/393/1350 px. Trace, video y screenshots están desactivados para evitar artefactos de credenciales. Las unitarias cubren contratos/errores, cancelación, HTML escapado y bloqueo de doble envío.

`contracts/openapi.json` es el snapshot generado del backend y revisado; `pnpm types:generate` regenera tipos transportados y `types:check` comprueba drift frente al snapshot, no frente a una API viva. Refrescarlo exige contrastar el backend real. Aquí no cambia ningún endpoint ni esquema backend.

`scripts/validation-legacy.py` sirve el legado sólo lectura en loopback 8080. `HC_SYNTHETIC_TESTS=1 node scripts/measure.mjs` compara Management cold/warm, tres rondas y dos anchuras contra la misma API, emitiendo sólo métricas. Declara alcance y límites de compresión; no es benchmark completo de producción. Evidencias y gates pendientes: `../../memory-bank/specs/migrationBackoffice/nextjs-migration/`.

La API fixture escucha por defecto en 127.0.0.1. Sólo para probar desde una máquina Podman aislada, `HC_QA_API_HOST=0.0.0.0` permite llegar desde el contenedor temporal; no usar este harness en un entorno compartido.

`python scripts/validation-regression.py` (con Python QA temporal y pgserver) ejecuta las pruebas backend existentes seleccionadas de auth/incidencias/Inventory/Management en otra BD nueva y detiene PostgreSQL. No sustituye la suite E2E.

## Ejecución del SDD de Inventory UI

`/next/inventory` muestra conteos parciales de primera página. Búsqueda/estado del catálogo y agrupación/prioridad de stock actúan sólo sobre la página recibida. Las fechas de consulta indican recepción local con referencia UTC, no timestamp de snapshot del servidor. Entradas/salidas, conteos y configuración de reorden confirman contexto activo; conversión de presentaciones y diferencia de conteo son orientativas. La compensación exige seleccionar un original del historial cargado, sin UUID arbitrario.

Una escritura incierta bloquea todos los formularios Inventory de la sesión en memoria, también después de navegar. El reconocimiento explícito permite revisar una nueva intención; no demuestra que la escritura anterior fallara. Desconectar/recargar limpia memoria sin revertir escrituras. No se añade idempotencia, conciliación exacta, endpoints, almacenamiento de navegador, identidad productiva ni disposición automática de auditoría.

La validación y las comprobaciones manuales de accesibilidad pendientes constan en `../../memory-bank/specs/inventory-manager-ui/plan.md`. Las pruebas utilizan sólo el harness API sintético aislado. Las dependencias de contenedor Linux requieren Vitest/build dentro del contenedor compatible; Chrome nativo macOS ejecuta E2E contra servidores temporales loopback. No existe script lint configurado.

Los bordes de campos activos y botones secundarios de Inventario usan el token muted existente para superar 3:1 sobre blanco. Se comprobaron estructura accesible, reflow a320px y ampliación CSS200%; siguen pendientes lector de pantalla real y zoom del navegador.


## Inventory UI-flow telemetry — 2026-11-02

La telemetría sintética de flujos UI añade POST /telemetry/inventory-flow con request cerrado (action, clinicId, itemId, direction/flowToken opcionales). Selección exige stock:read; inicio exige movement:write y configuración de artículo/clínica. Revalida recursos activos y alcance. El servidor emite flowId HMAC regional y credencial firmada vinculada a actor/clínica/artículo/dirección, caducada en máximo300s y limitada por Bearer sin extensión. Los gestos declarados usan la cola interna; POST /telemetry/events sigue rechazando estos tipos. La credencial no es una operación de stock ni prueba de clic humano. Sin persistencia ni dedup durable. Next captura clics confiables en enlaces de stock y primera interacción en campos de movimiento con memoria de sesión acotada, sin bloquear negocio. Véase [lote UI-flow](../../docs/specs/telemetry-event-capture/inventory-ui-flow-producers.md).


## Abandono de flujos de inventario — 2026-11-03

order_abandoned sigue flujos UI persistidos por selección/inicio. Actividad y confirmación autenticadas actualizan etapas sin ampliar la credencial300s; el procesador interno revisa hasta100 filas cada60s y cierra abiertos con≥30min de inactividad del servidor. Un movimiento in/out puede aportar X-Inventory-Flow-Id: sólo el vínculo exacto de actor/artículo/clínica/dirección/pais pasa a completed; otros abiertos coincidentes pasan a uncertain y no emiten abandono. Savepoints y una disposición conservadora separan fallos ordinarios de seguimiento del negocio. Sin cantidades, razones, tokens ni formularios en la tabla/eventos. Migración0013 crea sólo inventory_telemetry_flow. Retención/disposición y revisión de Cumplimiento pendientes; estado durable no implica entrega durable. Véase docs/specs/telemetry-event-capture/inventory-abandonment-producer.md para brechas y evidencia.


## Cierre acotado de telemetría — 2026-11-03

Contrato vigente 1.3.0: 39 tipos, 14 nullable. Auditoría de inventario con clínica explícita emite `audit_accessed`, `surface=inventory`, sólo servidor y después de respuesta 2xx completa. Revalida clínica/país activos, scope auditor e historia comparable; descarta historia desconocida/mixta sin alterar respuestas. API y consumidores requieren actualización conjunta: 1.2.0 se rechaza. Alcance sintético autorizado validado técnicamente: 31 tipos instrumentados parcialmente y 8 sin productores. Cobertura integral, entrega durable/retención y Cumplimiento pendientes. Véase `docs/specs/telemetry-event-capture/inventory-audit-and-close.md`; las versiones/matrices anteriores son históricas.
# Conocimiento educativo

`/next/knowledge` envía una consulta autenticada POST a `/knowledge/query`.
La navegación permite admin, technology y responsibleArea de patientAccess;
la API autoriza cada solicitud. Estados de carga/error/respuesta separados,
guard contra duplicados, reintento manual y descarte de respuestas tardías.
Pregunta y respuesta sólo en memoria; se borran al desconectar/401/recargar.
React muestra texto inerte. Sin configuración de modelos/proveedores/vectores
en el navegador; sólo políticas educativas, sin datos personales ni clínicos.
Proxy limitado a ese POST y respuestas sanitizadas; conserva los guards de
resultado incierto de escrituras. [Evidencia RAG](../../docs/specs/rag-knowledge-base/implementation-status.md).

## Evidencia RAG e incertidumbre documental — 2026-11-29

[Diseño](../../docs/rag/rag-design.md) y [revisión humana](../../docs/specs/rag-knowledge-base/human-answer-review.md)
registran dos vacíos esperados: Documento A no identificado y exactamente24h
fuera de las reglas menos/más de24h. Mostrar incertidumbre generada como texto;
nunca inventar cargo ni documento. Preguntas de512caracteres máximo; configuración
del proveedor/claves vectoriales sólo en servidor. Budgets9s API/10s proxy/15s
navegador,sin retry automático. RAG educativo opt-in,no habilitado por el enlace
de navegación. El sign-off humano final sigue pendiente.

## Receptor de telemetría general de Next

La configuración Next devuelve `/telemetry/events` relativo a la raíz. El runtime existente lo resuelve contra el origen del navegador antes de conectar, evitando anunciar hosts internos o puertos del proxy como origen de entrega. La configuración absoluta legacy sigue admitida. Contexto autenticado, contrato1.3.0, activación opt-in y ACK received permanecen iguales. Validar con pruebas Node de telemetría y `pnpm test`, `pnpm types:check`, `pnpm typecheck`; comprobar navegación general Next en E2E sintético aislado antes de activar.


## Contadores de telemetría — incremento HTTP autorizado

POST /telemetry/events devuelve HTTP200 exactamente con received, stored y rejected después delcommit. Son enteros no negativos yreceived=stored+rejected. Los inválidos se rechazan individualmente; fallo de persistencia sigue503. El contrato de eventos,tablaPostgreSQL yrecibos decolas internas no cambian.

El cliente compartido acepta ACKlegacyreceived yeltrescampos durante transición, valida claves/cuentas yfinaliza ellotemixto procesado sinreintentar eventosalmacenados. Actualizar/recargarclientes antesdeactivar elbackend. OpenAPIrespuesta ytiposgeneradosactualizados;modelo original/schemaVersionintactos. Estaadaptaciónfrontendexpresamenteautorizada sustituye larestricciónanterior sólo para esteincremento.

## Campos de telemetría de suministros

Formularios de Inventory incluyen categoría/caducidad, caducidad de lote,
coste exacto por unidad base/moneda/proveedorUUID en entradas y departamento en
salidas. La UI nueva exige coste/moneda en compras y general_consultation o
chronic_care en consumo. API conserva omisiones legacy como NULL; no acreditan
reporting completo. Backend conserva snapshots históricos, permisos regionales
y cinco eventos canónicos servidor1.4.0; servicio browser1.3.0 no cambia. Sin stock
editable ni datos de pacientes. GET /telemetry/report puede consultarse por el
proxy vigente con roles técnicos en entorno sintético; no dashboard de negocio
ni ETL implementados.

Actualización de dependencias de seguridad aprobada el 2026-12-17: Next16.4.5, Vite8.3.7 como peer de desarrollo explícito, ws8.23.3 y semver7.8.6 en el lockfile congelado. Se valida con instalaciones temporales limpias; los módulos existentes del workspace pueden seguir antiguos hasta reinstalarlos. Véase ../../docs/specs/telemetry-remediation/security-review.md.

## Reporting mensual de suministros

`/next/reporting` muestra los cuatro KPI del Monthly Clinic Supply Performance
Report desde el servicio de reporting existente. Dirección y Cumplimiento ven
el enlace; la autorización del backend exige además ámbitos jurisdiccionales US
y UK. Costes separados USD/GBP, mes devuelto visible y selector opcional para leer
una publicación existente. La página nunca dispara el ETL.

El proxy habilita sólo GET `/reporting/monthly-clinic-supply-performance` con
`month_start` opcional. Conserva bearer firmado, upstream fijo y respuesta privada
no-store. Carga, ausencia, incompletitud/indisponibilidad, respuesta inválida y
permisos son estados distintos; sólo muestra cero si lo devuelve el reporte
publicado. La sesión y cancelación existentes descartan respuestas obsoletas.

Se valida con instalación temporal del lockfile frozen sin tocar los módulos del
workspace: `pnpm test`, `pnpm typecheck`, `pnpm types:check` y `pnpm build`.
`tests/e2e/reporting.spec.ts` requiere además entorno E2E sintético loopback y
`HC_REPORTING_QA_FILE`, fixture temporal privada con tokens de prueba y resultados
persistidos esperados. `HC_REPORTING_SCREENSHOT` indica opcionalmente la ruta de
captura. Nunca incorporar esa fixture de tokens al repositorio.
Evidencias: `../../data/pipelines/PIPELINE_PRODUCTION_REPORT.md`.
