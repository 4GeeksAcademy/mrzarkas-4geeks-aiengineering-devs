# Mapa de migración

Cada entrada del file-manifest.json define origen, destino y hash de archivo, incluidos código, tests, migraciones, documentación, assets y configuración. No ejecutado. Los lotes agrupan esas entradas sin añadir ficheros a la aplicación.

| ID | Origen → destino | Tipo | Dependencias/referencias | Acción | Riesgo | Validación | Rollback |
|---|---|---|---|---|---|---|---|
| M01 | backend/** → services/central-api/** | código/config/tests | contexts Compose, scripts, README; inventario JSON | mover versionados, protegido sujeto D02 | alto | hashes iguales salvo paths aprobados; pytest/OpenAPI/Alembic | movimiento inverso, manifiesto |
| M02 | frontend/** → uis/website/** | código/assets/config/docs | scripts, Compose, enlaces docs | mover todo árbol versionado | medio | hashes, build, homepage/history/proxy | movimiento inverso |
| M03 | backend/tests/test_telemetry.py → services/central-api/tests/test_telemetry.py | test | docs/telemetry/event-schemas.json | corregir profundidad y comprobar paridad explícita | medio | ruta existe y JSON idéntico | restaurar test original |
| M04 | scripts/caching_inventory.py, profile_react_chronology.mjs, test_caching_frontend.mjs → mismas rutas | scripts | imports frontend y escaneo backend | modificar referencias concretas | bajo | scripts ejecutan mismo cálculo/casos | restaurar diff específico |
| M05 | docker-compose.yml → misma ruta | infraestructura local | tres contexts backend, uno frontend | cambiar sólo contexts tras D02 | alto | config sin interpolación sensible y build aislado | restaurar contexts |
| M06 | docker-compose.operational-incidents.yml → misma ruta | configuración histórica ejecutable | context/env_file backend | preservar historia; decidir actualización operativa D02 | alto | config y env_file accesible sin leer secreto | restaurar paths |
| M07 | README.md/es, aplicaciones README.md/es y docs vigentes → mismas rutas o destinos M01/M02 | docs | referencias JSON | cambios semánticos puntuales tras revisión | bajo | links/commands relativos correctos | restaurar sólo diff aprobado |
| M08 | memory-bank/**, .agents/**, AGENTS.md y evidencias métricas → mismas rutas | protegidos/historia | rutas previas | conservar; contradicciones registradas | bajo | hashes sin cambio | no aplica |
| M09 | backend/.env → decisión D03 | secreto ignorado | Settings env_file y compose histórico | NO mover sin aprobación | alto | sólo existencia/permisos, no valores | ruta original sin modificar contenido |
| M10 | backend/.venv et caches → misma ubicación provisional | entorno ignorado | shebangs/editable absolutos | conservar; reconstrucción local separada aprobada, no commit | medio | uv frozen/imports tras autorización | entorno antiguo conservado |

No colisiones versionadas en destinations; paquete app único. Recursos Next y Alembic mantienen estructura interna. No eliminación, descarte, reset ni git add/commit durante preparación. Renames futuros reconocibles por contenido/hash; no usar git mv que altere índice sin decisión de staging. Backoffice no se reubica.

## Disposición ejecutada

M01–M07 aplicados; M08 preservado; M09 movido a services/central-api/.env verificando igualdad privada de contenido; M10 antiguo conservado fuera del árbol y nuevo .venv recreado con lock congelado. directorios backend/frontend residuales renombrados a copias legacy en /private/tmp, no eliminados. Los 176 destinos existen. Sólo ocho archivos mapeados cambian contenido: seis README, env.example y ruta del test; código funcional/locks/migraciones idénticos. reference-disposition.json clasifica cada archivo con referencias. Copias de configuración/scripts originales para rollback en /private/tmp/healthcore-architecture-reference-backup.

## Cierre vigente — 2026-11-04

Continuación autorizada: dos expectativas de tests actualizadas al comportamiento existente; suite completa739 PASS sin skips. Revisión Chrome nativa desktop/móvil393×852/teclado completada. Estado final PASS en validation-report.md; fallos/bloqueos anteriores son historia. Lógica funcional/protegidos/contratos intactos.


## Alcance vigente autorizado — 2026-11-28

El desarrollador confirmó corregir y validar la restauración junto con la integración actual de Compose/backoffice, CORS y plantillas de entorno, dejando los documentos de negocio fuera y sin commits. Esto amplía el alcance inicial: `.yaml`, Next.js por defecto, puertos8080/3000/3001, enlaces y redirección UI, CORS limitado a development/test, y expectativas de pruebas relacionadas están autorizados. No se amplían lógica de negocio, API pública, permisos, esquema, dependencias ni procesamiento de datos. `memory-bank/**`, `.agents/**`, CONTEXT y documentos de negocio se conservan.

La preservación de REQ003/008/012/015 se evalúa con estas excepciones locales expresas; no se afirma identidad byte a byte de main.py/page.js ni del backoffice completo. El resto de la implementación, locks, migraciones, autenticación, auditoría y almacenamiento mantiene contenido. Los estados y comandos anteriores describen la entrega inicial. Resultado vigente y reproducción: [current-validation-report.md](current-validation-report.md), con evidencia en [current-validation-results.json](current-validation-results.json).
