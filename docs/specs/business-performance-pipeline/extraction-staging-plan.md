# Incremento autorizado — extracción y staging de entradas

2026-12-17. «continua» responde al siguiente paso indicado: extracción y staging
del ETL sintético. Incluye nuevos registros auxiliares reporting de ejecución/
entradas, extracción consistente, recuperación y pruebas en PostgreSQL aislado.
No incluye KPI calculados/publicados, destino mensual, Prefect/dependencias,
schedules, endpoints/grants, datos reales, CI/env/despliegue o commits.

El adaptador IO vive en `services/central-api/app/reporting`: la API existente es
dueña de conexiones/modelos/migraciones. El futuro orquestador en
`data/pipelines/business_performance` podrá delegar en este paquete instalado;
no se crea microservicio ni se añaden hacks de imports o un paquete sin instalar.
Las funciones puras de KPI y el orquestador no pertenecen a este incremento.

Se amplía el snapshot del cierre con una salida interna opcional de entradas
canónicas deduplicadas, tomada dentro de su misma transacción READ ONLY REPEATABLE
READ. Un cierre antiguo Complete nunca autoriza releer otra versión de los hechos.
El writer persiste corrida, manifiesto nuevo y todas las entradas en un único
commit; `Extracted` significa snapshot durable, jamás Completed/publicado. Para
Incomplete conserva motivos/control pero ninguna entrada lista para transformar.

El UUID de corrida arbitra con ON CONFLICT en PostgreSQL; parámetros distintos
rechazan replay, mismos parámetros recuperan el snapshot original aunque cambie
el origen. Corridas distintas guardan generaciones independientes. Como no hay
publicación compartida, leases/fencing del destino aún no se implementan.

Criterios: (1) extracción/manifest misma versión bajo escritura concurrente;
(2) sin cobertura/conflicto/pending no checkpoint Extracted; (3) mismo UUID/restart
y carreras no duplican entradas, parámetros incompatibles rechazan;
(4) caída en staging revierte todo; ACK perdido se verifica en BD;
(5) Decimal/mes original, cuatro tipos y whitelist sin PHI;
(6) comparación de snapshots detecta añadidos/eliminados/cambios y periodos
afectados, sin reparar ni publicar automáticamente;
(7) fuente original/migraciones previas/docs protegidos intactos, imports normales,
upgrades frescos/repetidos y regresión pertinente pasan.

Nueva migración0020 crea sólo `reporting.pipeline_runs` y
`reporting.pipeline_run_inputs`. El lector verifica cantidades/hashes/manifest
antes de devolver SnapshotRef/entradas. El snapshot se materializa en memoria;
la integración real de cobertura y límites de escala permanecen pendientes.
