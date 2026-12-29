# Proyección de revisiones ratificadas — T13

Autorización explícita en source-correction-authorization.md; alcance local sintético. SourceReplacement/ApprovedSourceRevision validan sólo los campos ratificados y precisiónInventory. SyntheticClosureControl añade revisiones y projected_expected sin cambiar serialización de controles antiguos.

SourceRevisions verifica el ancla canónica y su hash, aplica la cadena declarada a una copia y reescanea fuente/base/origen en un mismo snapshotRO/RR. No escribe Inventory/telemetry. Reprocesamiento exige los meses original/nuevo y la misma cadena de revisiones, sinfalsoCompleted. El hash de manifest incluye controles/anclas/proyección; publisher vuelve a validarlo.

SR01:corrección de coste/mes o clínica recalcula ambos grupos con origen intacto. SR02:cadena sucesora por hash y replay preservan generación/identidad. SR03:hash erróneo/clínica extranjera/coste incoherente/mes faltante bloquean antes de reemplazar última válida. SR04:fuente nueva tras ancla bloquea proyección vieja. SR05:controles ordinarios serializanigual; float/NaN/precisión/campos fuera de política rechazados. SR06:regresión/guards/Sourcemodels/HTTPcontratos/migracionesanteriores intactos.

No se implementa anulación,devolución,conversión monetaria,cambio de cantidad/tipo/país o escritura de fuentes. Atomicidad por país/mes; no se promete commit conjunto entre meses. La revisión real de gobierno/privacy permanece fuera de la ratificación sintética.
