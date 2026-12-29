# Incremento autorizado — transformación de los cuatro KPI

2026-12-17. «continua» responde al siguiente paso concreto: transformar entradas
extraídas en los cuatro KPI. Incluye cálculo puro, OutputRef y staging de salida
durable para revisión/recuperación. No incluye destino mensual publicado, fencing,
Prefect, endpoints, grants/schedules, dependencias o despliegue.

Se conserva el módulo instalado `app/reporting` de la API: cálculo puro sin IO/
reloj y adaptador de persistencia separado. El orquestador futuro en data/pipelines
puede reutilizarlo. No se duplica código en un paquete data/process sin instalar;
la separación física prevista en el diseño requerirá packaging propio posterior.

Fórmulas por clínica y mes UTC cerrado: SUM(total_cost) de entradas válidas;
COUNT de consumos únicos, reconciliado por los dos departamentos aprobados;
COUNT DISTINCT episode_id de activaciones; COUNT DISTINCT lot_id de flags válidos.
USD/GBP nunca se suman. NULL/coste flotante/currency-country conflictivo, identidad
contradictoria, clínica/episodio/lote desconocido o cobertura incompleta bloquean.
Cero sólo para clínicas explícitas cubiertas sin actividad. Sin recalcular costes
desde catálogo actual, redondear o interpretar correcciones fuera de contrato.

Se revalida SnapshotRef/entradas normalizadas/hash/controles antes del cálculo.
Dedup idéntica conserva una contribución; variantes de eventId/hecho bloquean.
Decimal exacto dentro de los límites de snapshots de fuente NUMERIC(...,6), sin
float; conteos compatibles con INTEGER del destino propuesto. Orden/hash estable
independiente de run_id/reloj/orden de entrada. Detalle departmental sólo evidencia
de reconciliación, no nuevos KPI/filas ejecutivas.

Nueva0021 crea `reporting.pipeline_transformations` y `pipeline_run_outputs`.
Una transacción reserva (run_id,calculation_version) y guarda checkpoint/todas las
filas; rollback o ACK perdido se resuelve en BD. No muta checkpoint de extracción,
fuentes ni generaciones anteriores. OutputRef Transformed no significa Completed.

Criterios: golden30.75USD/7.50GBP conconsumo2/stockout1/lote1; dedup/reorden/retry
deterministas; NULL/NaN/conflicto/overflow/country/clínica/lote bloquean; ceros
acreditados/departamentos reconciliados; staging transaccional/restart/race/ACK
verificado; fuente/telemetría técnica/migraciones previas/protegidos intactos y
regresión/migraciones PostgreSQL aisladas pasan. Sin PHI real o simulada.
