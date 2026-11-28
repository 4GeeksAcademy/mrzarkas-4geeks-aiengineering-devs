# Plan incremental

## Decisiones previas

- D01: confirmar que solicitud actual sustituye la excepción Dockerization y el límite del hito en AGENTS para trasladar ambas aplicaciones completas, incluida vista interna ya existente.
- D02: autorizar traslado byte a byte de auth/auditoría/conexiones/almacenamiento/migraciones históricas/Dockerfiles y cambios mínimos de contexts Compose; sin despliegue ni semántica nueva. Decidir configuración histórica ejecutable.
- D03: decidir .env ignorado y recreación .venv local; no leer/publicar secretos ni eliminar entorno anterior.
- D04: Memory Bank/Rules siguen fuera de alcance. Aceptar nota de discrepancia en este SDD en vez de sincronizar documentos protegidos. No se puede afirmar cumplimiento literal de actualización de toda documentación mientras esas exclusiones subsistan.

## A — Baseline / A-01

Auditoría y manifiesto, rama/commit limpio; OpenAPI JSON capturado. Completar baseline PostgreSQL aislado: misma suite y dataset sintético, nunca DB compartida. Registrar errores previos y test counts. Build frontend/contenedores y smoke UI antes de movimiento. Comandos backend desde backend: uv run --no-sync uvicorn app.main:app; uv run --no-sync pytest -q. Frontend desde frontend: pnpm build/start/dev. Compose desde raíz. No arrancar db-init contra volumen existente.

## B — Backend / B-01

Después D01–D03, mover archivos mapeados a services/central-api, sin cambiar módulo app, locks, auth, DB o migraciones. Corregir sólo ruta test/README. Instalar entorno congelado aislado autorizado. Gate imports, JSON paridad, hashes de código/migraciones, pytest y OpenAPI exacto; no avanzar si discrepancia funcional.

## C — Website / C-01

Mover árbol completo a uis/website, preservando rutas y framework. Actualizar scripts imports. Gate build y pruebas chronology/proxy, homepage/assets/internal history con fixtures sintéticos; desktop/mobile/teclado. Backoffice sin cambios.

## D — Integración / D-01

Cambiar contexts Compose autorizados, conservar hostnames, volúmenes, puertos, comandos y variables. No CI versionada encontrada. Dev Container limitación registrada, no reparación fuera de alcance. Gate config/build/arranque sólo en entorno aislado aprobado y pruebas integradas.

## E — Documentación / E-01

Actualizar ambos README locales/raíz y documentación vigente; revisar referencia por referencia. Evidencias, históricos, memory-bank y Rules intactos. Registrar excepciones D04, sin reemplazo global. Diagramas y comandos deben usar destinos reales tras ejecución.

## F — Cierre / F-01

Suite completa aislada baseline/post, hashes y OpenAPI, build, smoke auth/permisos/inventario stock derivado/auditoría, scripts/assets/UI y referencias versionadas. Revisar diff con detección de renames y nuevos archivos; ejecutar validate-delivery, estado válido sólo si gates pasan. Rollback verificado. Commit/push/PR/despliegue requieren aprobación separada y no forman parte de ejecución automática.

## Resultado de ejecución

D01–D04 resueltos por instrucción expresa del desarrollador del 2026-11-04. Traslado estructural aplicado según mapa; las discrepancias documentales protegidas se conservan. Baseline completa identificó dos aserciones antiguas de recuento de eventos; se mantuvieron sin reparación funcional. Post repite exactamente fallos y número de pruebas: no regresión observada. El gate literal de suite íntegramente verde no se alcanza; entrega final FAIL, con UI BLOCKED por navegador no disponible. Ningún commit autorizado/creado.

Stack temporal healthcore-architecture-check: puertos 18380/13380/18381, volumen nuevo propio, sin alterar entornos existentes. Entorno local Python recreado con uv sync --frozen y locks intactos. Restos del entorno anterior conservados en /private/tmp/healthcore-architecture-reference-backup/legacy-backend y legacy-frontend; sin borrar archivos. Rollback de 176 paths ensayado en copia temporal, sin tocar DB.

## Cierre vigente — 2026-11-04

Continuación autorizada: dos expectativas de tests actualizadas al comportamiento existente; suite completa739 PASS sin skips. Revisión Chrome nativa desktop/móvil393×852/teclado completada. Estado final PASS en validation-report.md; fallos/bloqueos anteriores son historia. Lógica funcional/protegidos/contratos intactos.


## Alcance vigente autorizado — 2026-11-28

El desarrollador confirmó corregir y validar la restauración junto con la integración actual de Compose/backoffice, CORS y plantillas de entorno, dejando los documentos de negocio fuera y sin commits. Esto amplía el alcance inicial: `.yaml`, Next.js por defecto, puertos8080/3000/3001, enlaces y redirección UI, CORS limitado a development/test, y expectativas de pruebas relacionadas están autorizados. No se amplían lógica de negocio, API pública, permisos, esquema, dependencias ni procesamiento de datos. `memory-bank/**`, `.agents/**`, CONTEXT y documentos de negocio se conservan.

La preservación de REQ003/008/012/015 se evalúa con estas excepciones locales expresas; no se afirma identidad byte a byte de main.py/page.js ni del backoffice completo. El resto de la implementación, locks, migraciones, autenticación, auditoría y almacenamiento mantiene contenido. Los estados y comandos anteriores describen la entrega inicial. Resultado vigente y reproducción: [current-validation-report.md](current-validation-report.md), con evidencia en [current-validation-results.json](current-validation-results.json).
