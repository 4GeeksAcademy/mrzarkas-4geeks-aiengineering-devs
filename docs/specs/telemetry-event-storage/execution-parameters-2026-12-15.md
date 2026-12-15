# Parámetros de validación y ejecución — 2026-12-15

Actualización posterior: el desarrollador autorizó aplicar elparche yvalidarlo aisladamente. [Corrección ejecutada](next-origin-fix-2026-12-15.md),[resultados](next-origin-fix-results-2026-12-15.json): código aplicado,Node78,Next78/tipos/build yChrome/SQL PASS;recursos temporales retirados. La imagen delstackhabitual todavía no se actualizó. Las comprobaciones yestado de propuesta siguientes conservan su momento anterior aesa autorización.

Incremento posterior deactivación: «ejecuta1y2» autorizó actualizar sóloNext eneldesarrollo habitual. [Activación completada](next-activation-2026-12-15.md),[evidencia](next-activation-results-2026-12-15.json): configrelativaactiva,ChromeHTTP200,SQL4eventos ynegocio/API/DB/otrosservicios conservados. Lasobservaciones anteriores delorigeninterno ylaimagenpendiente sonhistóricas.

Rama `feature/telemetry-event-storage`; HEAD `3208eaaaad5c9708436ba554fe6f1502b9f2992d`. Solicitud: comprobar parámetros de validación/ejecución y continuar con pendientes. Se hizo inspección de sólo lectura del entorno efectivo, Compose, herramientas, HTTP y metadata PostgreSQL, sin modificar .env, servicios, producto ni datos de negocio.

## Resultado de la comprobación

| Parámetro / componente | Valor efectivo / resultado |
| --- | --- |
| APP_ENVIRONMENT | development, igual en fuente privada y backend |
| API/web/backoffice | localhost8080/3000/3001; puertos distintos válidos, publicados en127.0.0.1 |
| BACKEND_URL | http://backend:8000, interno entre contenedores |
| BACKOFFICE_URL | http://localhost:3001/next, base pública correcta |
| Telemetría | enabled=true, modo compartido US/UK, keyVersionv1, TTL300s válido |
| Keyrings | 14 claves presentes,>=32bytes,distintas entre sí y deJWT,iguales en fuente/backend; ningún valor publicado |
| DATABASE_URL | dialecto asyncpg,hostdb,user/database/password concordantes con Compose; sin valores de credenciales publicados |
| RAG | enabled=true; Qdranthealthy,keysindex/read distintas; no consulta LLM ni comprobación nueva del corpus |
| Python/uv en backend | Python3.12.16 yuv0.8.22 |
| Node en Next | v24.21.0,coincide con engine>=24<25 |
| Herramientas del host | Node18.20.3 ypnpm enPATH; uv ausente; Node22.23.4 adicional para harness browser |
| PostgreSQL habitual | 16.15,head0014_telemetry_events,8columnas/4índices de telemetry_events |
| db-init | exited conexit0,comportamiento esperado de setup completado |
| Salud | db/qdrant/backend/frontend/backoffice-next healthy; Nginxrunning sin healthcheck configurado |

API /health,/status y/openapi.json devuelven200; DBconnected yPOST/telemetry/events conreceipt sóloreceived. Web/,backoffice/next,/next/inventory/stock y/next/knowledge devuelven200. Las páginas públicas no prueban consultas autenticadas ni readiness del proveedor LLM.

La configuración de telemetría legacy devuelve `http://localhost:8080/telemetry/events`; la de Next `/next/telemetry/config.json` devuelve **`http://0.0.0.0:3100/telemetry/events`**. AUD-01 queda confirmado en el stack habitual por lectura real, además de la simulación anterior. No se enviaron credenciales ni eventos de prueba a esa instalación.

Evidencia saneada: [execution-parameters-2026-12-15.json](execution-parameters-2026-12-15.json). Contiene sólo parámetros públicos,metadata y comprobaciones booleanas de secretos; no la configuración privada original.

## Comandos y condiciones de validación

La configuración se validó con `podman compose --profile test -f docker-compose.yaml config --format json`,capturando la salida en memoria y publicando sólo campos permitidos. Es exit0. Sin activar el perfil,test no aparece en la configuración efectiva; no es un servicio de arranque habitual.

**El servicio test de Compose usa la misma DATABASE_URL que backend**, APP_ENVIRONMENT=test ysinTELEMETRY_ENABLED declarado. No utilizarlo como sustituto de la full aislada: puede escribir en datos compartidos y no asegura ejecutar todas las integraciones de telemetría. La full correcta ya pasó en PostgreSQLtemporal849/0skips,documentada en [revalidation-report-2026-12-15.md](revalidation-report-2026-12-15.md).

Para el backoffice,usar la imagen QA existente conNode24 yfuentesro para `pnpm test`, `pnpm types:check`, `pnpm typecheck`; no ejecutar esos comandos conNode18 ni instalar tooling nuevo por inferencia. Node22 se usa sólo para el harnessChrome. Las pruebas del website no tienen script propio; su build es una validación distinta,no ejecutada por esta comprobación de parámetros.

El stack habitual ya está operativo. El comando documentado de arranque es `podman compose -f docker-compose.yaml up --build -d` desde raíz,pero vuelve a ejecutar setup/migraciones/seeds y no se lanzó aquí. No hubo necesidad de reiniciar,editar entornos o cambiar puertos para esta comprobación. Nunca confundir su volumen existente con las bases temporales de QA.

Consultas ejecutadas por lectura: inspect de containers/env pública/health/image/ports; versiones Python/uv/Node; SQLmetadata `current_setting('server_version')`,alembic_version,information_schema.columns ypg_indexes; HTTPsincredenciales. No se consultaron registros de pacientes/negocio ni se realizaron mutaciones SQL.

## Pendiente concreto: corrección de origen Next

Preparado [next-origin-proposal-2026-12-15.patch](next-origin-proposal-2026-12-15.patch),**no aplicado**. Cambia dos archivos de comportamiento:

1. `uis/backoffice/src/app/telemetry/config.json/route.ts`: devuelve el valor exacto `/telemetry/events` relativo a la raíz,en lugar de derivar un origen de request.url interno.
2. `uis/backoffice/operational-incidents/telemetry/runtime.js`: resuelve sólo ese valor exacto contra window.location.origin antes de crear el servicio; conserva endpoints absolutos legacy yla validación existente.

También incorpora pruebas focalizadas de config/runtime yactualización bilingüe de losREADME de backoffice/telemetría: ocho rutas en total. No cambia catálogo1.3.0,modelos Pydantic,contexto firmado,headers,ACK,pool,DB,Compose,.env oautorización. No confía en Host/X-Forwarded-Host ni admite destinos relativos arbitrarios. El service mantiene la comparación de origenAPI/receptor.

El parche pasó `git apply --check` sin aplicarlo. Copias temporales de sus fuentes pasaron cuatro testsNode (legacy/privacy más tres orígenes públicos) y ocho casos de config (development/test/staging/production,flagtrue/false),con campos públicos yno-store conservados. Todo fetch fue simulado; no equivale a build/Vitest/E2E de Next ni a corrección desplegada.

Criterios de aceptación del cambio futuro: configuración pública independiente del host interno; sesión/navegación general Next envían a origen del navegador ypersisten porSQLenentornoaislado; legacyconservado; gates/no-store/ACK/contexto intactos; tests/Nexttypes/build/E2E pasan; ninguna aplicación/env/migración ajena modificada. Verificar el cambio con una imagenNextQAaislada de estas fuentes antes de cualquier activación compartida; no instalar dependencias ni descargar imágenes por inferencia.

## Cierre y autorizaciones pendientes

La entrega de almacenamiento ya dispone de revalidación/evidencia/PASS; esta comprobación añade parámetros efectivos yuna propuesta para AUD-01. Los commits/push/PR requieren aprobación expresa distinta. No se crearon commits ni se publicó nada.

Aplicar el parche de Next requiere autorizar explícitamente la excepción al alcance que conservaba todo el frontend. AGENTS indica «Este hito no autoriza crear o modificar aplicaciones» y exige aprobación para archivos fuera del alcance previo; el plan de revalidación autorizado excluía AUD-01. La propuesta concreta está preparada yverificada en fuentes temporales para que esa autorización sea el paso final,antes de tocar la aplicación.
