> `durable_observations` mide registros nuevos del outbox frente a capturas, por
> fecha de creación del outbox. `unmeasurable_sources` conserva los dos tipos con
> denominador histórico/no observado desconocido; no niega la captura durable actual.
> `completeness=UNPROVEN` continúa siendo una afirmación sobre reconstrucción global.

> Continuación vigente: cinco tipos con outbox, captura de observaciones autorizadas,
> fecha de catálogo transaccional y escaneo regional con checkpoint. No prueba
> completitud retrospectiva/mensual ni cierre de calendario/gobernanza/Parte2.
> La limitación histórica de caducidad/rechazo best-effort queda sustituida en este
> alcance por observations-plan.md y la revisión de observaciones actual.

> Estado vigente del outbox, 2026-12-17: entradas/salidas y activaciones de
> umbral guardan captura en la transacción. Publicador regional con reintentos,
> ACK durable y recuperación tras reinicio real verificado. Backend877/118,
> Chrome/SQL y upgrade sin backfill pasan. Las propuestas históricas inferiores
> quedan resueltas sólo para esos tres tipos y el ámbito sintético habilitado.
> Caducidad/rechazo, calendario y gobernanza/Parte2 permanecen pendientes.
> Véase outbox-plan.md y outbox-live-restart.json.

# Conciliación de fuentes — continuación autorizada

El módulo interno `app/telemetry/source_coverage.py` compara hechos persistidos de
Inventory con sus capturas canónicas. No añade endpoints, repara registros ni
implementa ETL. Devuelve sólo contadores para un país y una ventana UTC semiabierta.
La transacción es PostgreSQL READ ONLY / REPEATABLE READ y carga únicamente los
campos de movimiento necesarios; no devuelve actores, motivos ni identificadores.

Se verifican entradas, salidas y activaciones de umbral mediante identidades del
hecho, snapshots de cantidad/categoría/coste/departamento y fecha original. Se
distinguen ausencia, duplicados, contenido discordante, receipt desconocido,
capturas sin fuente y campos de origen incompletos. Una ventana sin hechos se
marca `NO_SOURCE_FACTS`, nunca se presenta como cobertura probada.

Las pruebas PostgreSQL para US y UK producen tres estados:

1. Hechos completos reconciliados con las capturas y receipt.
2. Una entrada comprometida con captura deshabilitada: `missing=1`; emitir de
   nuevo desde esa fuente recupera la captura sin repetir el movimiento.
3. Duplicado discordante sin ledger y salida legacy sin departamento: se detectan
   por separado, sin borrar ni corregir datos.

La prueba HTTP/SQL independiente [business-source-coverage.json](business-source-coverage.json)
detecta dos hechos legacy capturados con campos incompletos. UK no tiene hechos en
ese fixture y se marca así; no es evidencia adicional de cobertura UK. Las pruebas
parametrizadas del backend sí ejercitan ambos países.

## Límite y siguiente decisión concreta

El resultado global permanece `UNPROVEN`: no existe un registro durable e
independiente de todas las observaciones de caducidad o de los intentos rechazados.
La deduplicación de capturas y un informe limpio no prueban entrega completa.

Para eliminar pérdidas entre operación y captura se propone un outbox transaccional:
registrar el hecho autorizado en la misma transacción que el movimiento/cruce;
publicarlo después con la identidad estable y ledger existente; confirmar entrega
durable y reintentar tras reinicio. El fallo de publicación no deshace una operación
comprometida, mientras que el rollback inicial también descarta su registro outbox.
No añadir Prefect ni un nuevo microservicio.

Esa propuesta requiere aprobar nuevo almacenamiento y el comportamiento cuando el
outbox no puede escribirse, con pruebas de rollback, reinicio, carreras y límites
regionales. No está implementada ni se considera ya autorizada por generar eventos.
Caducidad necesita además decidir cómo registrar observaciones y cubrir lotes no
consultados; un outbox de movimientos por sí solo no resuelve ese denominador.
El calendario laboral, la reapertura, la retención y la revisión real de Claire
continúan pendientes: no hay datos ni firma suficientes para fijarlos.
