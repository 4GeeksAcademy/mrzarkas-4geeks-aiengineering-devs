# Incremento autorizado — publicación atómica y concurrencia

2026-12-17. «continua» responde a publicación atómica/control de concurrencia.
Alcance: destino mensual exacto del briefing y nuevas auxiliares de lease,
generación/confirmación, publisher/lector internos y pruebas PostgreSQL sintéticas.
Sin endpoints, grants/schedules, Prefect/dependencias, despliegue o commits.

Nueva0022 crea monthly_clinic_supply_performance con UNIQUE(clinic_id,month_start),
pipeline_window_locks, pipeline_publications y monthly_publication_state. Países/
monedas separados. La tabla exacta no añade entorno a su UNIQUE; el estado del mes
vincula entorno/instancia de origen para rechazar colisiones en una misma BD.
Cambio de catálogo/país exige disposición futura, sin DELETE/adopción silenciosa.

Lease por instancia/país/mes adquirido con UPSERT/CAS, reloj de PostgreSQL, token
monótono y renovación/release por propietario/token. Publisher revalida fuente
read-only bajo lease, con el control original y reloj explícito de evaluación QA
(default UTC real); sólo reutiliza staged si el hash completo sigue igual. Cambios
posteriores a ese snapshot necesitarán una nueva revisión, no se promete inmovilidad.

FOR UPDATE de lease/estado, checks owner/fence/expiry y snapshot no anterior a la
última generación; upsert reemplaza métricas, preserva UUID y confirma claves/hash.
Destino, marker Completed y watermark/estado mensual se confirman en un commit.
Root pipeline_runs permanece checkpoint de extracción inmutable: la confirmación
de publicación es la prueba de Completed, no se altera su contrato anterior.
Rollback/ACK perdido consultan marker; reintento del mismo run no añade generación.
Lectura de mes en REPEATABLE READ no devuelve conjuntos parciales o hash inválido.

Criterios: conjunto completo/retry/UUID y moneda exactos; carreras y fencing tras
expiración rechazan worker antiguo; snapshot cambiado/antiguo/Incomplete bloquea;
fallo antes/durante commit conserva última válida y ACK perdido recupera;
renovación/release por CAS; namespace/catalogue conflitivos sin borrar; fuente y
previas intactas, fresh/repeat/emptyroundtrip y regresión pasan. Sin PHI.
Backfill multimes/disposición de clínicas y API/orquestación quedan fuera.
