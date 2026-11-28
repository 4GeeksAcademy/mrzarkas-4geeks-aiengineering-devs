# Requisitos EARS

Estado: propuestos para migración; no satisfechos por la documentación. Prioridad Must en todos.

## REQ-ARCH-001 — Ubicación backend

THE MONOREPO SHALL locate the central FastAPI backend under services/central-api/.

- Descripción/justificación: Ubicación backend para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: destino presente y backend versionado ausente.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa B descrito en plan.md.
- Tareas: B-01 y F-01.

## REQ-ARCH-002 — Ubicación website

THE MONOREPO SHALL locate the corporate website frontend under uis/website/.

- Descripción/justificación: Ubicación website para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: destino presente y frontend versionado ausente.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa C descrito en plan.md.
- Tareas: C-01 y F-01.

## REQ-ARCH-003 — Preservación funcional

THE SYSTEM SHALL preserve existing backend and frontend behaviour during and after relocation.

- Descripción/justificación: Preservación funcional para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: baseline y post suites/HTTP/UI coinciden.
- Dependencias: D01–D04 y baseline A; código y evidencia baseline.
- Validación: revisión del manifiesto/diff y gate de etapa F descrito en plan.md.
- Tareas: F-01 y F-01.

## REQ-ARCH-004 — Imports

WHEN Python packages are relocated, THE SYSTEM SHALL resolve internal imports without new undocumented runtime path modifications.

- Descripción/justificación: Imports para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: app.main importable desde directorio documentado; Alembic e imports auditados.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa B descrito en plan.md.
- Tareas: B-01 y F-01.

## REQ-ARCH-005 — Referencias

WHEN files are moved, THE SYSTEM SHALL update all required operational references.

- Descripción/justificación: Referencias para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: scripts, contexts y links locales resueltos.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa D descrito en plan.md.
- Tareas: D-01 y F-01.

## REQ-ARCH-006 — Contratos API

THE SYSTEM SHALL preserve endpoints, methods, schemas, status codes and authentication requirements.

- Descripción/justificación: Contratos API para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: OpenAPI idéntico; tests HTTP autorizados/denegados pasan.
- Dependencias: D01–D04 y baseline A; código y evidencia baseline.
- Validación: revisión del manifiesto/diff y gate de etapa F descrito en plan.md.
- Tareas: F-01 y F-01.

## REQ-ARCH-007 — Tests

WHEN test paths change, THE SYSTEM SHALL preserve coverage and execution from the documented working directory.

- Descripción/justificación: Tests para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: mismos tests recolectados; paridad JSON comprobada sin omisión silenciosa.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa B descrito en plan.md.
- Tareas: B-01 y F-01.

## REQ-ARCH-008 — Contenedores

WHERE container configurations exist, THE SYSTEM SHALL preserve build contexts, copy paths, working directories and startup commands.

- Descripción/justificación: Contenedores para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: build production/test y salud aislada pasan.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa D descrito en plan.md.
- Tareas: D-01 y F-01.

## REQ-ARCH-009 — Documentación

WHEN architectural paths change, THE SYSTEM SHALL update authorized current operational documentation.

- Descripción/justificación: Documentación para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: ambos README por aplicación y raíz coherentes; exclusiones protegidas registradas.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa E descrito en plan.md.
- Tareas: E-01 y F-01.

## REQ-ARCH-010 — Seguridad

THE SYSTEM SHALL preserve authentication, authorization, secret handling and auditability.

- Descripción/justificación: Seguridad para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: hash de código protegido idéntico y regresión de permisos/auditoría pasa.
- Dependencias: D01–D04 y baseline A; código y evidencia baseline.
- Validación: revisión del manifiesto/diff y gate de etapa F descrito en plan.md.
- Tareas: F-01 y F-01.

## REQ-ARCH-011 — Rollback

IF migration validation fails, THEN THE SYSTEM SHALL provide a procedure to restore the previous working structure.

- Descripción/justificación: Rollback para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: manifiesto verificable y restauración de rutas en entorno aislado.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa F descrito en plan.md.
- Tareas: F-01 y F-01.

## REQ-ARCH-012 — Ausencia de funcionalidad

THE SYSTEM SHALL preserve business logic and SHALL introduce no new functionality, dependencies, frameworks or API changes.

- Descripción/justificación: Ausencia de funcionalidad para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: locks y código funcional idénticos; sólo paths/tests/docs cambian.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa F descrito en plan.md.
- Tareas: F-01 y F-01.

## REQ-ARCH-013 — Historia

WHERE historical documents reference old paths, THE SYSTEM SHALL preserve their historical meaning.

- Descripción/justificación: Historia para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: evidencias/SDD históricos inalterados y clasificados.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa E descrito en plan.md.
- Tareas: E-01 y F-01.

## REQ-ARCH-014 — Rutas residuales

WHEN migration completes, THE SYSTEM SHALL contain no unresolved obsolete operational paths.

- Descripción/justificación: Rutas residuales para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: búsqueda versionada con disposición explícita de cada referencia.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa F descrito en plan.md.
- Tareas: F-01 y F-01.

## REQ-ARCH-015 — Interfaces independientes

WHERE independent frontend applications exist, THE SYSTEM SHALL preserve their boundaries and locations.

- Descripción/justificación: Interfaces independientes para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: uis/backoffice y packages/shared sin cambios no autorizados.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa C descrito en plan.md.
- Tareas: C-01 y F-01.

## REQ-ARCH-016 — Fallos

IF an unresolved dependency or migration conflict is discovered, THEN THE SYSTEM SHALL stop the affected step and document the blocker.

- Descripción/justificación: Fallos para reubicar sin alterar el prototipo sintético existente.
- Prioridad: Must.
- Aceptación verificable: D01–D04 resueltos antes de pasos dependientes; recoverability verificada.
- Dependencias: D01–D04 y baseline A; REQ-ARCH-003/006/010.
- Validación: revisión del manifiesto/diff y gate de etapa A descrito en plan.md.
- Tareas: A-01 y F-01.

## Estado condicionado

WHILE required approvals or safe baseline evidence remain unavailable, THE MIGRATION SHALL preserve the working applications at their existing paths. Aceptación: ningún movimiento/modificación protegida antes de aprobación; tarea A-01.


## Alcance vigente autorizado — 2026-11-28

El desarrollador confirmó corregir y validar la restauración junto con la integración actual de Compose/backoffice, CORS y plantillas de entorno, dejando los documentos de negocio fuera y sin commits. Esto amplía el alcance inicial: `.yaml`, Next.js por defecto, puertos8080/3000/3001, enlaces y redirección UI, CORS limitado a development/test, y expectativas de pruebas relacionadas están autorizados. No se amplían lógica de negocio, API pública, permisos, esquema, dependencias ni procesamiento de datos. `memory-bank/**`, `.agents/**`, CONTEXT y documentos de negocio se conservan.

La preservación de REQ003/008/012/015 se evalúa con estas excepciones locales expresas; no se afirma identidad byte a byte de main.py/page.js ni del backoffice completo. El resto de la implementación, locks, migraciones, autenticación, auditoría y almacenamiento mantiene contenido. Los estados y comandos anteriores describen la entrega inicial. Resultado vigente y reproducción: [current-validation-report.md](current-validation-report.md), con evidencia en [current-validation-results.json](current-validation-results.json).
