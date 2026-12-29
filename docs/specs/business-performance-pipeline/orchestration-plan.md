# Plan del incremento — Prefect y programación mensual local

2026-12-17. El desarrollador respondió «continua» al siguiente paso concreto:
orquestación Prefect y programación mensual del prototipo sintético. Esto autoriza
la dependencia necesaria y el código local de este incremento. No se interpreta
como permiso para Cloud, infraestructura compartida, despliegues, secretos, CI,
commits ni datos sanitarios reales. Expediente SDD dentro del encargo original.

## Alcance y arquitectura

Prefect3 instalado con uv en services/central-api existente. Orchestration y runner
empaquetados en app/reporting, reutilizando extracción/transformación/publicación;
sin segundo servicio ni sys.path. Data/pipelines documenta la entrada del pipeline.
Tres tasks pasan sólo UUID; controles, snapshots y conexiones permanecen internos.
No cambios de contrato HTTP, autenticación/JWT, nuevas migraciones ni grants.

El worker durable acepta executor opcional y filtro de ejecución/país. Las tareas
scheduled pasan por el runner Prefect; el lifespan manual existente mantiene su
comportamiento. SKIP LOCKED/worker token/partial unique index arbitran las carreras;
ningún estado de Prefect sustituye el marker de publicación de PostgreSQL.

Scheduler local opt-in: día1 00:15UTC, catch-up del trigger mensual actual, dos
meses cerrados recientes, clave hash estable por calendario/país/trigger/mes.
Missing calendar year bloquea nuevas solicitudes, sin fallback. Estados terminales
no generan otra ejecución en el mismo trigger; próximo trigger reabre los meses
permitidos, preservando generaciones. Cobertura ausente exige revisión/control y
una nueva solicitud manual supervisada; no se certifica cierre desde silencio.

## Criterios de aceptación

| ID | Criterio | Verificación |
|---|---|---|
| OP-01 | Dependencia uv/lock/export coherente, entrada CLI empaquetada | uv frozen/offline; imports y plan CLI |
| OP-02 | UTC00:15, dos meses, año2027 sólo y deadline regional/global exacto | calendario ratificado, cron real, límites y referencia completa |
| OP-03 | Identidad durable y exclusión regional/manual, reejecución sin duplicados | PostgreSQL concurrent enqueue, partial index, worker filters |
| OP-04 | Tres tasks reales; transitorio reintenta, cobertura inválida falla sin retry | Prefect local: estados y task runs reales |
| OP-05 | Completed sólo con publicación durable; ACK ambiguo/replay conservan marker | commit real con ACK perdido y lectura de marker |
| OP-06 | Local/private únicamente, sin Cloud/resultados persistidos/PHI | guard previo al engine, settings, UUID-only params y fixtures sintéticos |
| OP-07 | Regresión y guard de cambios previos pasan | suite completa PGtmpfs, guard SHA, diffcheck |

## Riesgos y límites

Calendario público2027 ratificado sólo para prototipo; enero2028 bloquea también
la nueva programación de diciembre2027 hasta aprobar ampliar la referencia.
Runtime opt-in debe permanecer activo para ejecutar ticks; no instala deployment,
server compartido, workpool, daemon ni CI. No alarma/SLA empresarial, backfill
multimes, cancelación o cobertura real automatizada. Reintentos transitorios:
3intentos por task, delays1/5seg; claim del worker600seg y retry durable hasta3
intentos; publicación mantiene fencing/lease propio y revalidación fresca.
Producción/piloto, retención, SSO, calendarios corporativos y revisión de Claire
siguen pendientes y fuera del alcance sintético de esta entrega.

## Cierre autorizado — 2026-12-18

«si autorizo» responde a la comprobación adicional explícita del último cierre.
La prueba detectó retención de Completed sin marker en el último intento; se
corrige el handler del worker y se repiten guard y suite completa. Sólo jobs.py,
selector QA y evidencias se modifican en este cierre; se preserva la política
ratificada, fuentes, contratos y controles. Evidencia final en delivery-review.
