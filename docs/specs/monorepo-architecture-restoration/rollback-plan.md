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
