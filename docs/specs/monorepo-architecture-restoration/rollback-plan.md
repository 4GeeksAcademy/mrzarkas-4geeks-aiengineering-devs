# Rollback propuesto

Disparadores: hash inesperado de lógica/migraciones/locks, diferencia OpenAPI, nuevo fallo de suite, import/assets/context roto, conflicto/permiso ausente. Detener únicamente etapa afectada; no desplegar estado parcial.

1. Registrar diff y nuevos cambios del usuario antes de actuar. No reset --hard, clean, rm, down -v ni restauración de DB.
2. Revertir únicamente cambios de referencias propios, desde copia/diff aprobado; nunca sobreescribir trabajo ajeno.
3. Mover inversamente cada entrada de file-manifest.json sólo si origen libre y contenido esperado. Pedir autorización de operación inversa si no la cubre aprobación de migración. Verificar hashes originales.
4. Reubicar .env sólo según decisión autorizada, sin modificar valores; conservar entorno antiguo hasta resolver baseline. No se han cambiado datos/esquema por la migración, por lo que no corresponde downgrade de DB.
5. Ejecutar comandos de baseline desde backend/frontend y comparaciones OpenAPI/tests/build. Mantener servicios existentes; recreación local sólo con autorización.

Rollback aún no ensayado. Antes de ejecutar migración, conservar manifest/baseline y backups de referencias en ubicación autorizada, sin copiar secretos a docs. No borrar directorios antiguos/artefactos hasta verificación y autorización expresa.

## Ensayo ejecutado

Movimiento inverso de las 176 entradas en copia disposable architecture-rollback-* bajo /private/tmp; para los ocho archivos con cambios documentales/path se restauró el contenido original de HEAD. Todos los hashes originales coinciden. No se revirtió aplicación ni DB compartida. Configuración original de raíz y scripts conservada en /private/tmp/healthcore-architecture-reference-backup. Secretos no están en reportes ni backups documentales; .env sólo se renombró conservando bytes.


## Alcance vigente autorizado — 2026-11-28

El desarrollador confirmó corregir y validar la restauración junto con la integración actual de Compose/backoffice, CORS y plantillas de entorno, dejando los documentos de negocio fuera y sin commits. Esto amplía el alcance inicial: `.yaml`, Next.js por defecto, puertos8080/3000/3001, enlaces y redirección UI, CORS limitado a development/test, y expectativas de pruebas relacionadas están autorizados. No se amplían lógica de negocio, API pública, permisos, esquema, dependencias ni procesamiento de datos. `memory-bank/**`, `.agents/**`, CONTEXT y documentos de negocio se conservan.

La preservación de REQ003/008/012/015 se evalúa con estas excepciones locales expresas; no se afirma identidad byte a byte de main.py/page.js ni del backoffice completo. El resto de la implementación, locks, migraciones, autenticación, auditoría y almacenamiento mantiene contenido. Los estados y comandos anteriores describen la entrega inicial. Resultado vigente y reproducción: [current-validation-report.md](current-validation-report.md), con evidencia en [current-validation-results.json](current-validation-results.json).

Para retirar sólo la integración UI, restaurar la plantilla previa de Nginx y el Compose/override de HEAD en una copia revisable, ajustar únicamente sus build contexts a services/central-api y uis/website, y conservar el proyecto `healthcore-inventory-validation`, su volumen y valores de entorno. Restaurar los enlaces compatibles con la UI elegida. Esta retirada requiere autorización; no implica downgrade de migraciones, borrar datos ni restaurar una base. Los secretos y el entorno existente no se modificaron en este cierre.
