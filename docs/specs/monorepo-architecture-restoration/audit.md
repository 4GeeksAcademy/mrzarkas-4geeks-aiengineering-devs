# Auditoría estructural — 2026-11-04

Estado: auditoría inicial completada; ejecución pendiente de autorizaciones y baseline PostgreSQL. No se ha trasladado ninguna aplicación.

## Referencia y autoridad

Rama `main`, commit `d5d8da4ebec02d9f8d2169236f56ee18def7da59`. Working tree inicial limpio, sin staged/unstaged/no rastreados. Sólo hay AGENTS.md raíz versionado. Contexto obligatorio e índices leídos; Rules 01/07/09 siempre activas y 02/03/05/06/08 revisadas. CONTEXT es briefing de negocio y no prescribe literalmente estas dos rutas. README raíz/services/uis y conventions establecen responsabilidad; el prompt solicita restaurar destinos concretos.

**Decisión previa:** commit `8570d01a030b3d26ba5eb0e9d5010715a08e17ca` trasladó central-api a backend para Dockerization. README raíz declara la excepción «explicitly authorized»; plan de inventario y SDD de telemetría la reconocen. No es una desviación sin explicación. La solicitud actual propone revertir esa excepción; hace falta confirmar el alcance protegido, sin sobrescribir historia.

AGENTS exige «conservar su ubicacion durante la auditoria, sin duplicar ni trasladar la aplicacion» y «Este hito no autoriza crear o modificar aplicaciones». La auditoría mantiene estas restricciones; decisión D01 pendiente para ejecutar. Memory Bank contiene rutas y recuentos históricos/obsoletos; se conserva íntegro por prohibición expresa. La skill validate-delivery también describe central-api como existente: se verificó que hoy está ausente, sin corregir la skill.

## Inventario real

- Backend único en backend: FastAPI `app.main:app`; routers inventory/auth/catalogs/compliance/incidents/management/telemetry/inventory flows. SQLAlchemy async, PostgreSQL, Alembic 0001–0013, uv/lockfile/requirements, Python 3.12, tests pytest. No conftest versionado. Paquete `app` conserva nombre e imports absolutos; no se requiere renombrarlo. Middleware de autorización, auditoría, finalización y CORS se conserva byte a byte.
- Frontend Next.js 16.4.3, React 19.3.1, pnpm 10.18.3; app/page.js, layout, CSS Modules, next/image local y icon.svg. Standalone build. Incluye `/internal/incident-history` y proxy privado `/api/incident-history`: trasladar el conjunto, sin rediseñar separación ya existente. BACKEND_URL usa hostname Compose backend, que debe conservarse.
- Backoffice independiente en uis/backoffice: Next.js y interfaces estáticas incidents/management, E2E Playwright y pruebas unitarias; permanece intacto. packages/shared y sus tipos permanecen.
- Compose raíz y operational-incidents contienen contexts backend; raíz contiene context frontend. Variante backoffice-next usa hostname backend y su contexto propio: conservar. No workflows CI/GitHub Actions, Helm/Kubernetes ni Makefile versionados detectados. Dev Container hace uv sync desde raíz sin pyproject raíz: limitación previa, no reparación implícita.
- Dockerfiles usan WORKDIR /app y COPY relativos al build context: traslado byte a byte viable al cambiar contexts. Contrato JSON empaquetado se resuelve con __file__ al lado de schemas. Alembic env inserta parents[1] en sys.path y tiene prepend_sys_path=.; mecanismo previo que debe documentarse, sin añadir nuevos hacks.
- Ruta sensible: tests/test_telemetry.py parents[2]/docs debe pasar a parents[3]/docs; su guard exists hoy puede ocultar ausencia. Scripts caching_inventory.py, profile_react_chronology.mjs y test_caching_frontend.mjs requieren rutas nuevas.
- Ignorados backend/.env, .venv, caches y pycache existen. No se leyó contenido de secretos. .venv contiene rutas absolutas y requiere reconstrucción local autorizada; no debe moverse ni versionarse como artefacto de aplicación. No hay node_modules frontend. No colisión versionada en destinations.

## Evidencia exhaustiva y límites

file-manifest.json inventaría cada archivo versionado de ambas aplicaciones, destino y hash. path-references.json inventaría archivos/líneas con rutas antiguas/canónicas incluyendo ocultos; no reproduce secretos ni payloads. Clasificación inicial exige revisión semántica por archivo: JSON de métricas, evidencias de auditoría y SDD anteriores se preservan históricamente; guías vigentes se actualizan sólo donde describen uso actual. env.example contiene documentación operativa pero se trata como protegido para aprobación. Referencias sin slash (cd backend, argumentos, nombres Compose) requieren revisión adicional: los nombres de servicio backend/frontend son vigentes y se conservan.

La baseline completa con PostgreSQL, build real, contenedores y UI no está validada en esta entrega documental. Ver validation-report.md. No se declara equivalencia funcional ni cierre de migración.

## Cierre vigente — 2026-11-04

Continuación autorizada: dos expectativas de tests actualizadas al comportamiento existente; suite completa739 PASS sin skips. Revisión Chrome nativa desktop/móvil393×852/teclado completada. Estado final PASS en validation-report.md; fallos/bloqueos anteriores son historia. Lógica funcional/protegidos/contratos intactos.
