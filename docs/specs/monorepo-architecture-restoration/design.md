# Diseño

Una única reubicación de cada árbol: backend → services/central-api; frontend → uis/website. app y sus entry points, esquema DB, routers, dependencias, URLs públicas y nombres Compose permanecen. No symlinks/duplicación/shims. Backoffice y paquetes compartidos intactos.

Profundidad aumenta un nivel: tests/test_telemetry.py parents[2]→parents[3], README relativos a raíz pasan ../→../../ según destino. Los paths locales de aplicación mantienen su significado; recursos empaquetados próximos a __file__ no cambian. Scripts de raíz cambian referencias explícitas de app. No cambiar un hostname backend por services/central-api.

No trasladar caches, .venv ni secretos por inferencia. Preparar aprobación de reubicación .env sin exponer ni alterar valores; alternativa decisión explícita de mantener ubicación y configuración. Sin dependencias nuevas. Código de auth, auditoría, almacenamiento y versiones Alembic sólo cambia ubicación si autorizado y debe mantener hash.

SDD en docs/specs sigue precedente telemetry-event-capture y tríada spec/plan/tasks. requirements.md contiene detalle EARS; spec.md es índice para conservar nomenclatura. No duplicar specs en raíz ni editar memory-bank.
