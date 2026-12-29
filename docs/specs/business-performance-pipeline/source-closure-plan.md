# Incremento autorizado: manifiesto interno de cierre

2026-12-17. El usuario pidió «continua» tras identificar el manifiesto como
siguiente paso. Alcance: evaluador interno, nueva persistencia append-only y
pruebas sobre PostgreSQL sintético aislado. No incluye ETL, publicación de KPI,
endpoint público, grants, schedules, dependencias ni despliegue.

El control de cobertura es una atestación explícita de pruebas: catálogo regional
versionado, intervalos por clínica, denominadores por tipo y digests de evidencia.
No se genera a partir del outbox ni del scanner. Sin control se persiste
`Incomplete`. No hay una vía HTTP ni conexión a un emisor real de atestaciones.

Se lee Inventory/telemetría/outbox/receipts en una transacción REPEATABLE READ,
READ ONLY. Sólo se seleccionan campos de suministros permitidos, nunca actor,
cuerpo, motivo o paciente. Una segunda transacción guarda el resultado, hashes
de entradas y agregados; un UUID de ejecución permite consultar una escritura
confirmada y reintentar sin sustituir una generación anterior. Un manifiesto
Complete certifica únicamente ese snapshot sintético, no el estado futuro ni
una publicación.

Criterios: los ocho del contrato de cierre, con la distinción de que los ceros
son recuentos reconciliados de fuentes, todavía no KPI publicados. Verificar
actividad perdida, cero demostrado frente a silencio, campos obligatorios,
duplicados y conflictos, ámbito regional, mes original/ventana de reapertura,
durabilidad/idempotencia, errores seguros y ausencia de datos sensibles.

Archivos previstos: módulo `app/telemetry/source_closure.py`, modelo auxiliar,
migración nueva 0019, tests, runner QA y documentación/evidencia. No se altera
`telemetry_events`, migraciones anteriores, Memory Bank, Rules o briefing.
