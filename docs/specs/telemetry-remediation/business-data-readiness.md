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

# Disponibilidad actual de fuentes de negocio

Continuación: existe conciliación interna de sólo lectura para entradas/salidas y
cruces, con pruebas de capturas perdidas, replay, duplicados, diferencias y legacy
incompleto. Esto mide cobertura en una ventana, sin garantizar todos los hechos.
Caducidad e intentos rechazados siguen sin denominador durable independiente;
completitud global `UNPROVEN`. Véanse source-completeness.md y business-source-coverage.json.

| Concepto | Estado | Evidencia / limitación |
|---|---|---|
| eventId | AVAILABLE_AND_VERIFIED | UUIDv5 por hecho/entorno/tipo, ledger durable y replays |
| Clínica/país | AVAILABLE_AND_VERIFIED | Movimiento y jurisdicción revalidados, referencias UUID organizativas; US/UK tests |
| Producto/categoría | AVAILABLE_AND_VERIFIED | Item y snapshotMovement; código de categoría cerrado; legadoNULL |
| Departamento | AVAILABLE_AND_VERIFIED | Out snapshot general_consultation/chronic_care; otros valores pendientes de catálogo |
| Lote/caducidad | AVAILABLE_AND_VERIFIED | Lot date prevalece sobreItem;0..30d por observación; legadoNULL |
| Cantidad/unidad | AVAILABLE_AND_VERIFIED | delta y unidad/presentación históricas, coste por baseunit |
| Coste/moneda | AVAILABLE_AND_VERIFIED | Decimal exacto, totalabs(delta)*unit_cost, USDUS/GBPUK, sinFX |
| Proveedor | AVAILABLE_NOT_VERIFIED | UUID suministrado/capturado exactamente; no catálogo ni integración de proveedores |
| Tiempo de hecho/recepción | AVAILABLE_AND_VERIFIED | occurred_at/flagobservado, ledgerreceived_at nuevo; pasado desconocidoNULL |
| Datos omitidos históricamente | NOT_HISTORICALLY_RECONSTRUCTABLE | Nunca inventar coste/departamento/categoría/caducidad pasados |

Cinco eventos canónicos de briefing disponibles desde operaciones reales. Cuatro de ellos alimentarán el pipeline futuro; direct_stock_edit_rejected queda fuera de sus4KPIs. No garantiza cierre de periodo, exactamente una vez desde dominio, periodicidad de escáner ni integraciónSupplier. Pipeline requiere gobernanza/calendario y completitud, no datos simulados para rellenar fuentes.
