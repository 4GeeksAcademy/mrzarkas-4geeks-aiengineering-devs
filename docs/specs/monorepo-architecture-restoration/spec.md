# Restauración de arquitectura

Estado vigente: PASS para restauración e integración local autorizadas el 2026-11-28; ver [informe actual](current-validation-report.md). El cierre de 2026-11-04 se conserva como evidencia histórica.

Requisitos: [requirements](requirements.md). Evidencia: [audit](audit.md), [manifest](file-manifest.json), [references](path-references.json), [baseline OpenAPI](openapi-baseline.json). Diseño: [design](design.md). Ejecución: [plan](plan.md), [tasks](tasks.md), [migration map](migration-map.md), [rollback](rollback-plan.md), [validation](validation-report.md).


## Alcance vigente autorizado — 2026-11-28

El desarrollador confirmó corregir y validar la restauración junto con la integración actual de Compose/backoffice, CORS y plantillas de entorno, dejando los documentos de negocio fuera y sin commits. Esto amplía el alcance inicial: `.yaml`, Next.js por defecto, puertos8080/3000/3001, enlaces y redirección UI, CORS limitado a development/test, y expectativas de pruebas relacionadas están autorizados. No se amplían lógica de negocio, API pública, permisos, esquema, dependencias ni procesamiento de datos. `memory-bank/**`, `.agents/**`, CONTEXT y documentos de negocio se conservan.

La preservación de REQ003/008/012/015 se evalúa con estas excepciones locales expresas; no se afirma identidad byte a byte de main.py/page.js ni del backoffice completo. El resto de la implementación, locks, migraciones, autenticación, auditoría y almacenamiento mantiene contenido. Los estados y comandos anteriores describen la entrega inicial. Resultado vigente y reproducción: [current-validation-report.md](current-validation-report.md), con evidencia en [current-validation-results.json](current-validation-results.json).
