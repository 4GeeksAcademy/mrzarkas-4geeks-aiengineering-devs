# PLAN — auditoría y remediación mínima

[SPEC](spec.md) · [Tareas](tasks.md) · [RTM](traceability-matrix.md) · [Reconciliación](reconciliation-report.md).

# # Estrategia y gates

La implementación futura conserva el ETL y la Parte3 ya integrados en `6e84af8`. Primero verificar lo existente; remediar únicamente fallos confirmados, funcionalidad ausente y documentación/evidencia pendiente. Una prueba faltante no demuestra un defecto. Esta sesión no ejecuta el plan de desarrollo.

G0: revisión/aprobación expresa del SPEC/PLAN/TASKS. G1: resolución de D2-05 antes de modificar fórmula o aceptar caducidad. G2: autorización concreta de nuevo almacenamiento/configuración de caché y metadata; no inferida de aprobar el plan. G3: validaciones aisladas y regresión Parte3/telemetría. G4: validate-delivery PASS y aprobación expresa de commit; push/PR/despliegue separados. Ningún gate habilita uso clínico real; revisión de Claire requerida para impactos protegidos.

Proponer `feature/business-performance-pipeline-resilience`, desde `main@6e84af8`. Rama no creada ni checkout/pull/rebase/merge ejecutados. Contiene diseño1e419e4 y correcciones576801f, más PR9/PR10. Working tree inicial sólo briefing no rastreado; no incluirlo en staging. Comprobar otra vez status/refs y autorización antes de cambiar rama. No hace falta reconstruir Parte1 ni integrar automáticamente main.

# # Componentes y responsabilidades

| Ubicación física | Reutilización / modificación mínima propuesta |
|---|---|
| data/pipelines/pipeline.py | Nuevo punto de entrada fino, sin cálculo/SQL propio, delega en CLI del paquete |
| data/pipelines/business_performance/src/healthcore_business_performance/orchestration.py | Mantener business_performance_flow y 3 subflows/3 tasks; añadir task de cálculo cacheable y task opcional; clasificador selectivo |
| mismo paquete: metrics.py | Mantener calculate_metrics puro; cambio de caducidad sólo tras D2-05 |
| mismo paquete: transformation.py | Mantener checkpoint por run/version; recibir cálculo reutilizable sin saltar validaciones ni persistencia |
| mismo paquete: publication.py, jobs.py, requests.py | Conservar upsert, leases, marker y solicitudes; cambios sólo si las nuevas pruebas evidencian defecto |
| mismo paquete: extraction.py | Verificar snapshot/quality; bounds de lectura sólo con diseño compatible y autorizado, sin editar source_closure |
| mismo paquete: cli.py / evaluation.py (propuestos) | CLI finita y evaluación agregada; funciones reutilizables, no servidor nuevo |
| services/central-api/app/reporting/ | API existente: DTO/policies/router/modelos; contrato HTTP sin ampliación; nueva metadata interna propuesta en models/auxiliar |
| services/central-api/alembic/versions/ | Sólo nueva revisión si G2 autoriza auxiliar; número se decide tras inspeccionar head futuro. Nunca editar0014–0025 |
| data/raw y data/process | No nuevos dumps de eventos ni duplicación del ETL; process contiene datasets, no código |
| data/eval/business-performance/ (propuesto) | Resúmenes agregados sintéticos por ejecución/país, escritos sólo por task opcional autorizada |
| services/central-api/tests/ | Ampliar pruebas existentes, reutilizando harness PostgreSQL aislado; tests nuevos sólo para brechas |

Ruta lógica `services/reporting/` equivale al módulo central; `services/telemetry/analysis.py` equivale a `app/telemetry/analysis.py`. No crear shim/segunda API. El diseño conceptual de transformaciones en data/process entra en conflicto con Rule04 y traslado aprobado: conservar cálculo puro en el paquete de pipelines. No modificar las aplicaciones ni subflows Parte3 por literalidad de rutas.

# # Flow y contratos internos

```mermaid
flowchart TD
    CLI[CLI raíz o API autorizada] --> Q[(Solicitud durable en PostgreSQL)]
    Q --> J[Dispatcher existente y lease]
    J --> F[business_performance_flow: run UUID]
    F --> ES[extract_subflow existente]
    ES --> ET[extract_task crítica: snapshot/checkpoint]
    ET --> TS[transform_subflow existente]
    TS --> TT[transform_task crítica: validar snapshot]
    TT --> CT[calculate_metrics_task: cache de cálculo propuesta]
    CT --> CP[Checkpoint de salida para ESTE run]
    CP --> LS[load_subflow existente]
    LS --> LT[load_task crítica: upsert y marker]
    LT --> M[(Publicación confirmada)]
    M --> O[evaluation_snapshot_task opcional: return_state=True]
    O --> I[Inspección explícita del estado]
    I --> Z[(Metadata interna separada)]
    M --> B[Board pack Parte3 existente]
```

Nombres existentes: función `business_performance_flow`, nombre Prefect `business-performance-flow`; tasks `extract_task`/`extract-business-events`, `transform_task`/`transform-business-metrics`, `load_task`/`load-business-metrics`; hijos `extract_subflow`, `transform_subflow`, `load_subflow`. Nuevos nombres propuestos D2-01/02: `calculate_metrics_task` / `calculate-business-metrics` y `evaluation_snapshot_task` / `evaluate-business-publication`. No renombrar los existentes.

Flow/subflows siguen UUID-only. extract_task devuelve número de inputs canónicos confirmados; transform_task devuelve run UUID textual; load_task devuelve filas publicadas. La task nueva de cálculo recibe un descriptor seguro de snapshot verificado y hashes/versiones, y devuelve `{rows,department_counts,calculation_version,country,month_start,catalogue_digest,output_hash}` sin run UUID ni datos crudos. Las lecturas necesarias resuelven el snapshot dentro del worker; los campos de clave se obtienen y verifican fuera de la task cacheable, no se confía en hashes aportados por API. Ninguna conexión/DSN/evento completo en parámetros Prefect. La evaluación recibe run y Prefect execution UUID más referencia de publicación; devuelve resumen/código seguro, sin KPI alternativo ni board pack duplicado.

Tras marker confirmado, invocar la task opcional con `return_state=True`, inspeccionar estado y recuperar fallo con `raise_on_failure=False`. Escribir resultado/diagnóstico interno y devolver salida de negocio explícita; no retornar el estado fallido opcional como resultado del flow, lo que podría convertirlo en Failed. Sus fallos nunca compensan ni borran publicación. Fallos críticos siguen Failed/Incomplete; la Parte3 mantiene mismas refs, parent-child y marker.

# # Extracción y transformación

Reusar scan regional consistente y snapshot inmutable. SQL parametrizado por ventana/tipos/entorno/país; leer sólo campos permitidos. Input canónico: eventId, timestamp aware, schemaVersion1.4.0, tipo, clínica/país/departamento, movimiento/episodio/lote y coste/moneda según tipo. Ledger aporta recepción sólo para reconciliación, nunca decide mes. Inventory/control autorizados verifican actividad y cobertura; no aportan KPI sustituto. Sin control o coste/identidad histórica no reconstruible: Incomplete y última publicación intacta.

Límites R09: hoy _snapshot materializa eventos/dominio. Proponer presupuesto configurable validado con dataset sintético, sin fijar cifra empresarial. Un cap posterior a materializar no limita memoria y no basta. T04 debe diseñar/validar preflight y límites efectivos en la MISMA transacción del scan mediante adaptador/factory acotada del paquete, o proponer paginación propia en data que reutilice validadores; si la API interna de _snapshot impide hacerlo sin editar telemetría, bloquear ese incremento y presentar decisión separada. Nunca truncar ni cambiar source_closure automáticamente. El volumen esperado/rendimiento requiere medición QA, no SLA inventado.

Fórmulas y edge cases en SPEC. Mantener Decimal exacto y hash determinista. Cache se aplica al cálculo puro; `transform_business_metrics` conserva validación/persistencia por run. Eventos tardíos/revisiones se asignan por tiempo del hecho, recalculan grupos afectados y utilizan los dos meses cerrados ratificados; backfill antiguo explícito. Ningún evento de pacientes ni escritura fuente.

# # Persistencia, idempotencia y concurrencia

Reutilizar destino10columnas y UNIQUE `(clinic_id,month_start)` de0024; UUID estable, upsert sustituye totales completos. Campos run/version/hash/generación viven en linaje auxiliar, nunca se agregan al contrato mensual. Transacción regional de publicación contiene filas completas, linaje, marker, generación/estado; staging previo invisible a GET. Rollback preserva publicación anterior. Marker/hash/generación confirma ACK ambiguo.

Exclusión DB por source_instance/country/month con lease y fencing; solicitudes activas tienen índice único por entorno/país/mes. CLI usa la MISMA solicitud durable/dispatcher que API; no invoca flow saltándose claim/control. Ventanas solapadas se reservan ordenadas; publicador verifica snapshot fresco y fence vigente. La expiración o cache hit nunca autoriza snapshot viejo a sobrescribir nuevo. CLI/API compiten mediante PostgreSQL, no un mutex de proceso. Un intento nuevo con nueva key/UUID puede tener metadata independiente, no nuevas claves de KPI. Idempotency-Key igual/parámetros distintos409; mismo pedido reutiliza run; no borrar registros al reintentar.

Mantener heartbeat30s, renovación timeout10s, lease manual120s/Prefect600s existentes; probar recuperación y token viejo. No extenderlos sin evidencia. Cada mes tiene transacción propia; backfill no es una transacción global multimes y nunca se presenta como pack completo mientras falte una partición. GET global lee generaciones completas de ambos países en snapshot; no mezcla publicaciones incompletas ni monedas.

# # Resiliencia y retries propuestos

| Categoría / task | Política | Máximo por ejecución | Fin / justificación |
|---|---|---|---|
| Extracción externa | retries=2, retry_delay_seconds=[1,5], timeout60s |3intentos | Reutilizar valores actuales locales; sólo timeout/conexión/serialization/deadlock transitorios tipados |
| Transformación IO/checkpoint | retries=2,[1,5],timeout30s |3 | Checkpoint idempotente; MetricsInvalid/cobertura/config no reintentables |
| Cálculo cacheable con lectura de checkpoint | retries=2,[1,5],timeout30s propuesto |3 | Lectura transitoria del snapshot puede recuperarse; cálculo puro/contrato inválido no se reintenta |
| Carga externa | retries=2,[1,5],timeout60s |3 | Upsert/marker/fence hacen replay seguro; ACK ambiguo se verifica antes de repetir |
| Snapshot opcional IO | retries=1,[1],timeout10s propuesto |2 | IO transitorio local; permisos/ruta inválida permanentes, no bloquean negocio |
| Registro metadata auxiliar | retries=2,[1,5],timeout10s propuesto |3 | Upsert por execution/task, sin duplicar; caída total se declara metadata pendiente |

Clasificación explícita conserva causa segura antes de envolverla: desconexión/timeout o SQLSTATE40001/40P01 transitorios; contratos/config/auth/currency/fence inválidos permanentes. No reintentar `Exception` genérico como recuperación. Transitorio no equivale a no crítico: extracción/carga inválida detienen negocio. Optional sólo después de publicación confirmada.

Dispatcher tiene hasta3intentos durables existentes, aparte de retries Prefect; techo potencial3x3=9 intentos por task IO si cada ejecución llega a esa etapa. Documentar ambos contadores y probar el límite; no añadir retries de flow/subflows (siguen0). Reutilizar checkpoints/marker reduce repetición. Comentarios futuros explican valores locales sin afirmar SLA. No usar jitter/servicios distribuidos obligatorios nuevos.

# # Caché: D2-01 pendiente de autorización

No cachear transform_task completa: persiste staging y metadata. Añadir task de cálculo reutilizable y dejar IO esencial con NO_CACHE. `cache_key_fn` devuelve SHA256 de JSON canónico versionado compuesto por source_instance confiable, environment, country, UTC[start,end), input_hash ordenado de claves/contenidos, snapshot_hash de controles, catalogue_digest, policy_hash, versión de extracción, calculation_version y parámetros efectivos. Hash canónico excluye run UUID/received_at/tiempos operativos si no alteran cálculo; cambios de catálogo/cobertura/revisión/fórmula sí invalidan. No usar sólo mes ni cantidad de filas.

`cache_expiration=timedelta(hours=1)`, `persist_result=True` sólo para esa task, JSON seguro con Decimal textual interno; resultado sólo agregados y hash. Descriptor persistido verificado antes de invocar, resultado/hash/ámbito verificados después incluso en hit. Corrupto/no encontrado -> miss/recalcular snapshot verificado; fallo de validez crítica no se oculta como cache miss. Carga exige chequeo fresco de fuente independientemente del TTL.

Reuso entre ejecuciones/procesos exige DOS persistencias: resultado en directorio regional estable y metadata de clave/expiración en el backend Prefect local estable. Actual local_runner usa HOME temporal eliminado y persistencia desactivada; sólo cambiar result_storage no basta. Propuesta reutilizar runtime local Prefect existente con HOME estable regional protegido, analytics/logging API desactivados y API/key Cloud prohibidas. No requerir Cloud, Server compartido, workers distribuidos ni deployment; el engine local existente puede usar backend efímero con SQLite duradera si la versión3.9.5 lo permite. La viabilidad de reabrir índice/cache en otro proceso se prueba antes de aceptar diseño. Sin prueba real de segunda ejecución, requisito queda NOT VERIFIED/BLOCKED, no se da por satisfecho.

No reutilizar directorio entre países/entornos ni escribir en repo datos de runtime. Ubicación concreta y retención técnica requieren G2; usar temp regional persistente dentro de QA para pruebas. Si el runtime actual no soporta reuso con aislamiento, presentar alternativa mínima para aprobación; ningún servicio nuevo por defecto. Preservar guard local/sintético y no desactivar seguridad para habilitar caché.

# # Metadata y evaluación: D2-02 pendiente de almacenamiento

Reutilizar pipeline_requests para ciclo durable, pipeline_runs/inputs/transformations/outputs para checkpoints, pipeline_executions para ejecuciones Prefect y publication marker para éxito de negocio. records_processed = inputs canónicos confirmados en staging, no rows_loaded ni filas físicas duplicadas; rejected se registra aparte cuando existe evidencia, sin inventar conteos. Inicio/fin/status/error_code ya existen; una caída en extracción puede dejar0 antes del snapshot. Cancelación/crash conserva evidencia Running/lease expirado hasta recuperación; timestamps no se inventan.

Los errores secundarios, origen CLI/API y cache_hit no caben hoy en schema cerrado de pipeline_executions. Proponer auxiliar `reporting.pipeline_execution_diagnostics` (nombre nuevo D2-02, no existe): clave `(prefect_flow_run_id,task_name)`, estado/tiempos/código seguro, cache_hit nullable y origin CLI/API/scheduled validado. Sólo metadata agregada, sin eventos/actores/tokens. Nueva migración autorizada, no modificar0025 ni destino. Registro opcional se escribe tras conocer estado, fuera de transacción de negocio. Fallo de esa escritura se reintenta y muestra diagnóstico operacional seguro pendiente; no confundir ausencia de evidencia con éxito. Prueba de DB caída exige recuperación eventual de metadata o reconoce límite: ninguna solución PG-only garantiza escribir mientras PG no existe. No añadir cola externa para ocultar esa limitación.

Snapshot opcional sólo un resumen agregado run/país/mes/counts/hash/status, path generado por UUID confiable sin input de ruta libre; escritura atómica/replay idempotente bajo directorio autorizado. No exportar el board pack existente otra vez ni datos fuente. Retención real requiere Claire; no heredar24meses Inventory. Fallo secundario: publicación Completed, diagnóstico Failed, CLI0, status HTTP existente Completed. Cambiar enum o exponer warnings requiere autorización pública adicional y no se propone para este incremento.

# # CLI y API

No sustituir `reporting-orchestrate`, que programa/dispatch y tiene --plan/--once. Falta comando finito de un mes cuyo éxito refleje ejecución, no sólo Dispatched. Nuevo `pipeline.py` importa paquete INSTALADO y delega en `cli.main`; no sys.path hack ni copia de ETL. El entorno Python3.12 configurado incluye rueda central y paquete data; Hatch editable externo se reinstala cuando cambie código, según README actual.

Comandos futuros desde raíz:

```sh
python data/pipelines/pipeline.py
uv run --project services/central-api --frozen python data/pipelines/pipeline.py
uv run --project services/central-api --frozen python data/pipelines/pipeline.py --country US --month-start 2027-08-01
```

`uv run python ...` sin --project requiere entorno activado apropiado; no hay pyproject raíz y no crearlo por conveniencia. Sin argumentos: mes previo UTC y país de configuración explícita autorizada; país desconocido2 antes de conectar. `--country`, `--month-start`, `--run-id` para recuperar, y `--idempotency-key` para replay son propuestas cerradas D2-03; recuperar run usa mismos parámetros/ámbito. Clave nueva intencional representa corrida distinta. Sin overrides temporales engañosos de reloj en operación; en QA se fija reloj sintético aprobado. Actual fecha2026 no soportada por policy2027: falla2 claro, no simula2027 silenciosamente. Año2028 requiere decisión separada.

Validar configuración existente sin editar ni volcar .env; no carga implícita de archivo secreto de raíz por entry point. Mantener environment development/test y PostgreSQLloopback. Código0 sólo marker válido, aunque falle opcional;1Failed/Incomplete/error crítico;2uso/config/año no soportado. stdout JSON agregado sanitizado; Ctrl-C cancela cooperativamente y conserva metadata (código130 propuesto). No obligar a scheduler ni deployment para correr mes manual.

API conserva tres rutas del briefing más polling, schemas y roles existentes. POST202durable y dispatcher actual siguen; no BackgroundTasks efímero ni cálculo en GET. Pruebas auth/scopes,422/409/503, petición paralela/event loop, restart y default último mes completo. Compatibilidad Parte3: mismos subflows UUID-only, hash/output y DTO mensual; board pack consume exactamente publicación existente.

# # Validación y fases

| Fase | Incremento / gate de salida |
|---|---|
| F00 | T01–T02: baseline, matriz oficial, R05 y aprobaciónSDD; sin desarrollo en esta sesión |
| F01 | T03: comprobar packaging/dependencias ya presentes, configuración futura, autorizar auxiliares si necesarias |
| F02 | T04–T06: verificar ETL/KPI/carga existentes; remediar sólo defecto confirmado y fórmula trasG1 |
| F03 | T07–T08: retries selectivos, task opcional y cache; pruebas reales Prefect entre procesos |
| F04 | T09–T10: concurrencia/marker/metadata y diagnósticos opcionales; DB aislada |
| F05 | T11: entry point reutilizable, salida finita, CLI raíz real |
| F06 | T12: validar API existente/compatibilidad; no nueva lógica ETL |
| F07 | T13–T15: seguridad, regresión técnica/Parte3, E2E y RTM resultados |
| F08 | T16–T18: docs/control de diseño, entrega y preparaciónGit sólo si autorizada |

Unitarias: cuatro fórmulas, nulos, cero cobertura, desorden/dedup/tardíos/límitesUTC, claves y clasificación. Integración: migraciones existentes fresh en PG aislado, tipos/constraint/upsert/rollback/marker/metadata; no downgrade poblado ni base compartida. Resiliencia: conexión transitoria, permanente primer intento, exhausted, optionalFailed, ACK ambiguo, reinicio/cancelación. Idempotencia: comparación negocio completa, mismas/nuevas claves, ventanas solapadas y procesos CLI/API con barreras deterministas. Cache: miss/hit, dos UUID/procesos, TTL1h, cambios de contenido/control/fórmula/params, corrupto y carga aun en hit. API: contrato/roles/no-run/default/errores/restart. Regresión: telemetry/report y sources iguales; subflows y board pack actuales. E2E: dataset sintético independiente12clínicas9/3, CLI -> SQL -> GET/pack, sin sumar monedas.

Reutilizar `services/central-api/tests/reporting_test_database.py` y harness existentes tras demostrar aislamiento; no ejecutar suites SQL simplemente con .env actual. Evidencias JUnit/SQL/headers/estados sanitizadas y asociadas a V-IDs; los tests históricos no sustituyen nueva ejecución. No tests destructivos contra datos reales ni builds/deployments en esta sesión. Inspección documental sólo valida documentos.

# # Rollback y control del diseño

Cambios futuros separados por responsabilidad; detener worker propio, volver a versión previa autorizada de código y conservar datos/publicaciones/metadata. Desactivar NUEVA evaluación/cache mediante configuración autorizada puede ser rollback del incremento; no desactivar Parte3 ni controles. Cache inválida se deja expirar/se excluye por versión, sin borrar archivos automáticamente. No ejecutar downgrade de auxiliares pobladas ni eliminación de datos; conservar evidencia y aprobar recuperación separada. Reusar marker para resolver commit incierto; no compensar por borrado de KPI.

F08 amplía PIPELINE_DESIGN con comando raíz, ciclo/cadencia, políticas y decisiones R05/cache/optional, preservando historia; cambio de fórmula no es editorial y exige G1. README local y español coherentes. En esta sesión el diseño histórico permanece intacto. Commit/push/PR/merge/despliegue requieren instrucciones expresas nuevas; el SDD sólo prepara alcance revisable.


## Revisión posterior vigente —2026-12-30

Este contenido conserva el baseline/historia. La ratificación y autorización posterior cierran G1/G2; ver [conformidad vigente](current-compliance.md), [autorización](authorization-2026-12-30.md) y [revisión del incremento autorizado](resilience-delivery-review.md). Los estados anteriores no describen el runtime actual. Se mantiene la limitación de calendario2027 y el alcance exclusivamente sintético.
