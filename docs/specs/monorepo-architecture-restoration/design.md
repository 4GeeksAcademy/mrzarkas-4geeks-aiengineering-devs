# Diseño

Una única reubicación de cada árbol: backend → services/central-api; frontend → uis/website. app y sus entry points, esquema DB, routers, dependencias, URLs públicas y nombres Compose permanecen. No symlinks/duplicación/shims. Backoffice y paquetes compartidos intactos.

Profundidad aumenta un nivel: tests/test_telemetry.py parents[2]→parents[3], README relativos a raíz pasan ../→../../ según destino. Los paths locales de aplicación mantienen su significado; recursos empaquetados próximos a __file__ no cambian. Scripts de raíz cambian referencias explícitas de app. No cambiar un hostname backend por services/central-api.

No trasladar caches, .venv ni secretos por inferencia. Preparar aprobación de reubicación .env sin exponer ni alterar valores; alternativa decisión explícita de mantener ubicación y configuración. Sin dependencias nuevas. Código de auth, auditoría, almacenamiento y versiones Alembic sólo cambia ubicación si autorizado y debe mantener hash.

SDD en docs/specs sigue precedente telemetry-event-capture y tríada spec/plan/tasks. requirements.md contiene detalle EARS; spec.md es índice para conservar nomenclatura. No duplicar specs en raíz ni editar memory-bank.


## Alcance vigente autorizado — 2026-11-28

El desarrollador confirmó corregir y validar la restauración junto con la integración actual de Compose/backoffice, CORS y plantillas de entorno, dejando los documentos de negocio fuera y sin commits. Esto amplía el alcance inicial: `.yaml`, Next.js por defecto, puertos8080/3000/3001, enlaces y redirección UI, CORS limitado a development/test, y expectativas de pruebas relacionadas están autorizados. No se amplían lógica de negocio, API pública, permisos, esquema, dependencias ni procesamiento de datos. `memory-bank/**`, `.agents/**`, CONTEXT y documentos de negocio se conservan.

La preservación de REQ003/008/012/015 se evalúa con estas excepciones locales expresas; no se afirma identidad byte a byte de main.py/page.js ni del backoffice completo. El resto de la implementación, locks, migraciones, autenticación, auditoría y almacenamiento mantiene contenido. Los estados y comandos anteriores describen la entrega inicial. Resultado vigente y reproducción: [current-validation-report.md](current-validation-report.md), con evidencia en [current-validation-results.json](current-validation-results.json).
