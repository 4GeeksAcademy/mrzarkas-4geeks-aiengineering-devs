# Outbox de suministros — alcance y aceptación

2026-12-17. El usuario solicita «contninua» tras describir el siguiente paso:
guardar eventos con la transacción, publicar/reintentar y verificar rollback,
reinicios, concurrencia y regiones. Se implementa ese incremento de almacenamiento
para entradas/salidas y cruces de umbral; no caducidades ni intentos rechazados.

1. Migración nueva0017 y modelo auxiliar para payload cerrado1.4, identidad estable,
   país/entorno, estado pendiente/entregado y reintento seguro. Sin backfill, edición
   de migraciones previas ni cambio de las ocho columnas de telemetry_events.
2. En la transacción existente: validar jurisdicción/configuración, observar cruces
   obligatoriamente cuando esa captura esté habilitada, crear outbox y confirmar
   junto con el movimiento. Si no puede persistirse, rollback y503 saneado; nunca
   confirmar un movimiento elegible sin su registro pendiente. Telemetría deshabilitada
   u otro país configurado mantienen el comportamiento previo, fuera de la garantía.
3. Publicador dentro de la API existente: lotes regionales limitados, locks SKIP LOCKED,
   ledger idempotente y ACK durable antes de marcar entregado. Publicación fallida
   deja pendiente con backoff; un reinicio retoma la base. Sin mensajes de error crudos.
4. Lifecycle periódico y señal postcommit; perder la señal no pierde el registro.
   Caducidad/rechazo y productoreslegacy siguen best-effort, sin afirmar completitudglobal.
5. PostgreSQL sintético: atomicidad/rollback, fallo outbox, fallo storage, commit
   ambiguo/reinicio, dos publicadores concurrentes, conflicto retenido, región/entorno,
   activación/corrección y pruebas de regresión. README bilingües y revisión final.

No endpoint nuevo, contratoHTTP cambiado, dependencia, microservicio, Prefect/ETL,
históricos fabricados, entorno compartido, datosreales, commit o despliegue.
La semántica de503 en captura habilitada es parte concreta del incremento solicitado:
la garantía requiere que escritura de negocio y registro durable tengan el mismo destino.
