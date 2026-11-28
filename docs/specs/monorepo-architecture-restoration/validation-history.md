# Revisión de entrega — restauración del monorepo

## Tarea y referencia

Restaurar backend en services/central-api y website en uis/website, conservando comportamiento. Fecha 2026-11-04; rama main; baseline d5d8da4ebec02d9f8d2169236f56ee18def7da59. Working tree inicial sólo contenía el SDD preparado; no modificaciones de usuario sobrescritas. No staging/commit/push/PR/despliegue.

Autorización: mensaje «ejecuta las specs de docs/specs/monorepo-architecture-restoration/ para refactorizar nuestra aplicación y setearla como debe», posterior al mapa y petición concreta de aprobación. D01–D04 aceptadas. Memory Bank/Rules/AGENTS intactos, contradicciones de rutas preservadas. La migración no cambia tratamiento de PHI, retención, permisos ni contratos; no atribuye aprobación de producción o cumplimiento legal.

## Archivos inspeccionados y diff

Contexto obligatorio, índices Memory Bank/Rules/skills, Rules 01–09 y conventions; README raíz/docs/services/uis y aplicaciones; configuración Compose, Dockerfiles, Dev Container; manifest/referencias/SDD; código de entradas/imports/config/Alembic/telemetría, scripts y tests. file-manifest.json cubre los 176 archivos reubicados; comparación contra SHA256 original y HEAD verifica todo contenido, incluidos no rastreados del destino. Sólo ocho archivos del mapa tienen contenido cambiado: seis README, env.example y test_telemetry.py (parents[2]→parents[3]). Código funcional, API, auth, auditoría, locks, SQLAlchemy y migraciones permanecen idénticos. uis/backoffice y packages intactos.

Configuraciones y scripts: contexts Compose nuevos; nombres de servicio/backend URLs/volúmenes/puertos originales intactos. Tres scripts de caching resuelven árboles nuevos. README bilingües y guías actuales actualizadas; evidencia histórica preservada con disposición por archivo en reference-disposition.json. .env renombrado sin cambiar bytes ni publicarlos; nuevo .venv reconstruido con uv frozen. Restos de backend/frontend conservados en /private/tmp/healthcore-architecture-reference-backup/legacy-*; rutas antiguas ya no existen en el árbol.

## Matriz validate-delivery

| Criterio | Estado | Método y evidencia |
|---|---|---|
| AC-01 contexto | PASS | Lecturas de CONTEXT/AGENTS y tres documentos obligatorios, índices/Rules/README |
| AC-02 negocio | PASS | Traslado exclusivamente estructural, datos de prueba sintéticos; sin capacidad nueva |
| AC-03 arquitectura | PASS | 176 destinos presentes; backend/frontend ausentes; backoffice intacto |
| AC-04 Rules | PASS | uv/pnpm conservados, central API única, READMEs bilingües; Rules intactas |
| AC-05 protegidos autorizados | PASS | Instrucción posterior al mapa/confirmación; protegidos funcionales sólo renombrados, .env bytes iguales |
| AC-06 secretos/PHI | PASS | Diff de contenido/documentos revisado; hashes de código protegido; secreto no publicado; bases nuevas sintéticas |
| AC-07 validaciones obligatorias | FAIL | Suite baseline/post tiene los mismos 2 fallos; build/import/OpenAPI/HTTP/rollback pasan; UI visual no disponible |
| AC-08 criterios de tarea | FAIL | Ubicaciones y paridad verificados; gate literal de suite íntegramente verde y visual completo no satisfecho |
| AC-09 alcance | PASS | Manifest, diff de configuraciones/scripts/docs y nuevos archivos revisados; sin cambios funcionales |
| AC-10 evidencia | PASS | JSON baseline/post/OpenAPI/resources, manifest y disposición; resultados no ejecutados marcados |

## Requisitos EARS

| Requisito | Resultado y evidencia |
|---|---|
| 001/002 | PASS: services/central-api y uis/website, 176 destinos únicos |
| 003 | BLOCKED para equivalencia integral: hashes/build/HTTP y 737 PASS idénticos; visual faltante |
| 004 | PASS: entorno frozen recreado y app.main importable; no hacks nuevos; mecanismo Alembic previo conservado |
| 005 | PASS: contexts/scripts/env_file y links rebased; disposition de referencias históricas/protegidas |
| 006 | PASS de contrato: OpenAPI idéntico 41 paths; pruebas HTTP de la suite sin regresiones |
| 007 | PASS de preservación: 739 tests antes/después, mismos fallos; paridad JSON explícita y ruta corregida |
| 008 | PASS: build API production/test, web y Compose aislado saludable |
| 009 | PASS dentro del alcance D04: ambos README/guías vigentes; Memory Bank/Rules excluidos expresamente |
| 010 | PASS: hashes auth/auditoría/persistencia intactos; regresión de permisos/inventario preservada |
| 011 | PASS de procedimiento: ensayo inverso de 176 archivos en copia temporal y hashes originales |
| 012 | PASS: lógica/frameworks/locks/contratos byte a byte, sin dependencias nuevas |
| 013 | PASS: historia y evidencia no reescritas; notas de ubicación actual y disposition |
| 014 | PASS operativo: scripts/config usan destinos; restos legacy fuera del árbol; comentarios históricos sin efecto operativo |
| 015 | PASS: backoffice y paquetes independientes intactos |
| 016 | PASS: bloqueos registrados; sin cambios funcionales para ocultar fallos previos; cierre no PASS |

## Comandos y resultados

- Baseline final: `/private/tmp/healthcore-inventory-py312/bin/python /private/tmp/architecture_validation.py backend` — exit1, **737 passed / 2 failed**, sin skips, 7.20s. Nuevas bases pgserver y seeds; NullPool sólo en arnés para loops legacy.
- Post: mismo comando con `services/central-api` — exit1, **737 passed / 2 failed**, sin skips, 7.27s. Exactamente mismos tests fallan: `test_real_postgresql_status_and_optional_sampler` y `test_real_api_security_and_regional_http_correlation`. Expectativas antiguas cuentan eventos adicionales de api_request_completed. Fallos previos, no corregidos porque hacerlo cambia tests fuera de la reubicación.
- Intentos iniciales de baseline: sin DB 695 PASS/6 FAIL; primer arnés incompleto 724 PASS/12 FAIL/3 skips; productores apagados 732 PASS/7 FAIL. Corregidos seed/config del arnés, no aplicación. El resultado final anterior sustituye esas ejecuciones como comparación.
- `podman build --target production -t hc-architecture-api-baseline backend` y post `... -t hc-architecture-api-post services/central-api` — exit0.
- `podman build -t hc-architecture-website-baseline frontend` y post `... -t hc-architecture-website-post uis/website` — exit0; mismo image ID 3ca9ad2bb583, build cache válido porque fuentes iguales.
- `podman build --target test -t hc-architecture-api-test services/central-api` — exit0.
- `UV_CACHE_DIR=/private/tmp/healthcore-uv-cache /private/tmp/healthcore-inventory-py312/bin/uv sync --frozen --python /opt/homebrew/bin/python3.12` desde central-api — exit0 tras autorizar acceso PyPI; lockfiles intactos.
- app.openapi() desde nuevo .venv, DATABASE_URL vacío/APP_ENVIRONMENT=test/TELEMETRY_ENABLED=false — exit0: JSON idéntico a openapi-baseline.json, 41 paths; contrato empaquetado igual a docs/telemetry/event-schemas.json.
- `node scripts/test_caching_frontend.mjs` con Node temporal disponible — exit0, mismos casos chronology/forwarding; warning previo MODULE_TYPELESS_PACKAGE_JSON. Opción histórica experimental-default-type no disponible, comando de docs corregido sin cambiar package.json.
- `python3 scripts/caching_inventory.py` — exit0; rutas canónicas, resultado temporal.
- `podman compose -p healthcore-architecture-check --env-file /private/tmp/architecture-compose.env up --build -d` — exit0. Proyecto/volumen nuevo y puertos 18380/13380/18381; db-init ejecutó migraciones/seeds sólo allí. Servicios existentes no recreados.
- HTTP: API /status connected200; web /, /internal/incident-history e icon200; backoffice / y /management/200. 12 recursos locales de HTML (imagen/CSS/JS/icon)200; http-resource-checks.json. Primer intento de URL de imagen falló400 por no decodificar &amp; en el arnés; corregido con html.unescape, sin modificar aplicación.
- Rollback ensayado en copia disposable bajo /private/tmp: 176 movimientos inversos y hashes originales verificados, sin tocar DB real.
- `git diff --check` — exit0. Sin cambios staged. Renames aparecerán como borrados/orígenes y nuevos/destinos hasta staging; identidad demostrada por manifest y hashes, sin necesidad de commit.
- UI visual/móvil/teclado: NOT RUN; cua.createBrowserTab(iab) no disponible y cua.listBrowsers devuelve []; HTTP no sustituye revisión visual.

## Riesgos y acciones pendientes

1. Dos aserciones previas de telemetría dejan la suite global roja. Revisar esas expectativas en tarea de pruebas separada; no cambiar productores de negocio para ajustarlas.
2. Verificación visual/teclado pendiente en navegador disponible. No declarar equivalencia visual exhaustiva.
3. Memory Bank/AGENTS/skill conservan referencias históricas u obsoletas por exclusión D04; consultar este SDD y README raíz para ubicación operativa.
4. Copias/entornos temporales pueden caducar. Stack de validación aislado queda activo en puertos 18380/13380/18381, con volumen propio; no se borra. No despliegue a producción.

## Estado final

**FAIL** conforme a validate-delivery: migración estructural implementada y sin regresión nueva observada, pero el gate de suite íntegramente verde falla por dos tests previos. Además, comprobación visual BLOCKED por ausencia de navegador. F-01 y gate completo A-01 permanecen abiertos; no se declara tarea completamente terminada ni autorizada para producción.
