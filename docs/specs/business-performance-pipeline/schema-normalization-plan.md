# Normalización del contrato mensual — T08

Continuación autorizada por «continua» tras la revisión del esquema. Sólo prototipo sintético local: nueva0024, modelos/publisher y pruebas aisladas. No se cambia0019–0023ni se migra una base compartida.

## Cambio concreto

Se conserva la tabla física14columnas como monthly_clinic_supply_performance_legacy. Se crea la tabla normativa10columnas con los mismosUUID/valores y se copian4metadatos a monthly_clinic_supply_lineage. No se elimina la tabla original ni sus datos. El publisher confirma tabla+linaje+marker+estado en una transacción y las lecturas internas conservan sus atributos mediante proyecciones. ContratosHTTP/KPI/monedas/fuentes intactos.

La migración bloquea publicación concurrente y exige no tener propietarios activos. Downgrade con datos se rechaza; el roundtrip vacío QA sigue permitido. No se aplica al entorno compartido en esta tarea.

## Criterios

SC01: diez columnas exactas/TEXT/UNIQUE. SC02: datosUUID/métricas/linaje/marker preservados de0023poblada. SC03: replay y nueva publicación conservanUUID/incrementan generación sin modificar archivo legado. SC04: propietario activo bloquea migración sin cambios; release permite retry. SC05: downgrade poblado rechazado, emptyQA roundtrip pasa. SC06: regresión completa/protegidos/contratos/fuentes originales intactos.
