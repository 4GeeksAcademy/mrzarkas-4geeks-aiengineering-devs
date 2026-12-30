# IO interno de reporting sintético

## Ubicación vigente del ETL

El ETL y sus flows viven en `data/pipelines/business_performance/src/healthcore_business_performance/`. La API central conserva HTTP, permisos, DTO y modelos compartidos. `app.reporting.service` traduce errores HTTP y delega en `healthcore_business_performance.requests`: `monthly_pack`, `run_status` y `submit`. El POST conserva202 y el worker ejecuta después la solicitud durable. No hay implementación ETL duplicada. El paquete se incluye en la rueda de la API mediante Hatch force-include; pytest añade su src y Docker copia la carpeta. Los estados antiguos de preparación son historia anterior al traslado.

## API reporting y despacho manual

| Ruta | Comportamiento |
|---|---|
| GET `/reporting/monthly-clinic-supply-performance?month_start=YYYY-MM-01` | DTO exacto, costes Decimal como números JSON, ambos países en un snapshot; default último mes común completo |
| GET `/reporting/pipeline-runs/latest?country=US` | Estado visible de solicitud/publicación; filtro no concede ámbito |
| POST `/reporting/pipeline-runs` | Body month_start/month_end/country/mode + Idempotency-Key;202/Location tras registro durable, sin esperar ETL |
| GET `/reporting/pipeline-runs/{run_id}` | Polling; UUID desconocido/ajeno404 |

JWT firmado existente con jurisdiction_ids obligatorios: lectura direction/
compliance requiere US+UK; status añade technology/admin en su ámbito; ejecución
technology/admin y backfill de un mes sólo admin. Política local ratificada, sin
modificar capacidades globales/emisión JWT. Scope vacío deniega. Errores sanitizados
y private/no-store; GET sin ETL, inputs desconocidos rechazados, logs de acceso
conservan plantilla/status sin URL arbitraria. CORS/ingress/UI no modificados;
usar clientes API/same-origin existentes.

0023 guarda solicitudes y controles sintéticos sólo del servidor.
`jobs.register_control` es interno de operador/tests, sin equivalente HTTP. Sin
control, Incomplete, nunca cero. Lifespan arranca dispatcher local sólo dev/test:
SKIP LOCKED/token/retries/recovery, extracción/cálculo/publicación reales y estado
derivado de marker confirmado. No es programación mensual/Prefect. Referencia sólo
2027; POST exige mes UTC cerrado y ventana2meses; backfill anterior de un mes exige
control con evidencia manual registrada. HTTP no acepta controles ni reloj ficticio.

Mismo actor/key/parámetros recupera receipt202 Pending original, aunque polling ya
muestre Completed/Incomplete o expire la ventana; no crea otra ejecución. Parámetros
distintos/otra solicitud activa de ventana409. Nueva key para nuevo run tras estado
terminal. ACK de registro desconocido se resuelve con replay de la key. El emisor
JWT existente admite jurisdiction_ids; sin emisor nuevo ni fallback de ámbito.

## Publicación mensual

`publication.publish_business_metrics` publica un país/mes desde salida verificada
(nueva0022). El reloj sintético de evaluación es control QA explícito; por defecto
usa UTC actual. Revalida origen read-only bajo lease durable; hash incompleto/
cambiado, snapshot antiguo, conflicto de ámbito/catálogo o fence vencido bloquean.
Cambios posteriores del origen requieren una nueva revisión; no se asume congelado.

`acquire_window`/`renew_window`/`release_window` usan reloj PostgreSQL y CAS por
propietario/token; recuperación incrementa fence. Bloquea lease/estado, reemplaza
métricas con UNIQUE(clinic_id,month_start) conservando UUID y confirma destino,
marker Completed y generación/watermark en un commit. Rollback conserva última
válida. `read_publication` recupera ACK desconocido y confirmación histórica;
reintento del mismo run no incrementa generación.

`read_month` fija país/mes/generación completos en READ ONLY REPEATABLE READ y
verifica filas con staging. Sin packs parciales ni suma de monedas. Entorno/
instancia quedan vinculados al destino físico del mes; cambios de catálogo exigen
disposición futura explícita, sin DELETE. Checkpoints anteriores inmutables;
marker de publicación prueba Completed. Sólo sintético: sin Prefect/programación
mensual/grants de producción o aprobación clínica. Backfill multimes/gobernanza
real siguen pendientes.

Implementa extracción, cálculo puro de KPI y staging durable de salidas. Se
empaqueta dentro de `app` con router/dispatcher manual: sin servidor separado,
dependencias nuevas o deployment Prefect. El futuro orquestador
en `data/pipelines/business_performance` puede reutilizar IO y cálculo sin cambiar
sus contratos.

## Transformación de métricas

`metrics.calculate_metrics(snapshot)` es puro: revalida snapshot/control/hash,
deduplica hechos idénticos, bloquea variantes conflictivas y genera una fila por
clínica cubierta/mes UTC. Fórmulas: SUM(total_cost) de entradas con Decimal; COUNT
de consumos únicos, reconciliado con los dos departamentos aprobados; episodios
distintos activados; lotes distintos en riesgo. USD/GBP separados. Sin precios de
catálogo actuales ni float. NULL/NaN/coste/departamento/episodio/lote ausentes o
actividad incompleta no producen cero. Cero sólo con cobertura explícita completa.

Costes conservan precisión de NUMERIC(18,6)/(38,6) de la fuente, sin redondear a
céntimos; la aritmética detecta pérdida de precisión. Conteos compatibles con
INTEGER. Orden/hash reproducibles sin runId, orden de entradas o reloj. Detalle
departamental es reconciliación, no nuevas filas KPI. Hashes de entrada/cálculo/
salida conservan responsabilidades de linaje separadas.

`transformation.transform_business_metrics(factory, run_id)` lee el snapshot
extraído durable y confirma en un commit checkpoint `pipeline_transformations`
y todas las filas `pipeline_run_outputs` (nueva0021). `(run_id,version)` arbitra
reintentos concurrentes. `load_output` verifica cantidad/país/mes/moneda, totales
departamentales y hashes; resuelve ACK desconocido/reinicio. Rollback no deja
checkpoint o filas parciales. Extracción/generaciones anteriores intactas.
`Transformed` es staging, no Completed/publicación. Publicación mensual separada;
sin Prefect/router/cambios de permisos.

`extract_business_events` recibe factory/control sintéticos explícitos, UUID de
corrida, entorno/país, mes UTC y reloj de evaluación; devuelve SnapshotRef interno.
Países separados. La extracción comparte READ ONLY REPEATABLE READ con el cierre:
un manifiesto Complete anterior no certifica una nueva lectura del origen.

Nueva Alembic0020 crea sólo `reporting.pipeline_runs` y `pipeline_run_inputs`.
Una transacción reserva UUID y confirma manifiesto y todas las entradas dedup.
`Extracted` confirma ese checkpoint; `Incomplete` conserva motivos sin entradas
utilizables. Ninguno es publicación KPI ni flow Completed. Destino, watermark y
lease/fence son objetos separados; corridas de extracción permanecen inmutables.

Mismo UUID/parámetros recupera el checkpoint original; otro control/ámbito produce
`ExtractionConflict`. Ante ACK desconocido, `load_snapshot` verifica estado durable,
manifiesto, cantidades y hashes. Rollback no deja corrida/manifiesto/entradas
parciales. Nueva UUID permite observar cambios o repetir una generación Incomplete.

Entradas conservan IDs de fuente/evento y datos normalizados supply whitelist,
nunca tags arbitrarios, actor, mensaje, motivo, paciente o credenciales. Hechos
semánticos repetidos cuentan una vez; Decimal se conserva como string sin float;
el mes procede del hecho. Catálogo de clínicas esperado permanece para un futuro
cálculo de filas cero. El cálculo utiliza sólo esas entradas inmutables.

`compare_snapshots` informa entradas añadidas/eliminadas/cambiadas y particiones
clínica-mes afectadas. Rechaza comparaciones entre entornos/países/instancias; no
repara fuentes, realiza backfill automático ni publica.
La protección de histórico Inventory sigue activa. Una revisión conflictiva de
telemetría bloquea el cierre; comparar snapshots verificados no autoriza reescribir
movimientos inmutables ni publicar una revisión Incomplete.

Pruebas sólo PostgreSQL tmpfs aislado: `--transformation` en fixtures vacías,
`--metrics` para golden puro; la regresión completa incluye ambos.
Para extracción, runner QA `--extraction` en fixtures vacías,
o `--full` en otra instancia nueva. Las fixtures mensuales se conservan; no repetir
sobre meses ya poblados. Relojes sintéticos2027 ejercitan el calendario aprobado,
no operación real actual. Materialización en memoria, cobertura real, escala,
permisos efectivos, retención y revisión legal permanecen pendientes.
[English](README.md).

## Backfill interno de varios meses

`healthcore_business_performance.backfill.reprocess_months` reutiliza extracción, transformación y
publicación para una lista explícita de meses cerrados de 2027. Es una función de
operador local confiable: UUID de lote, país/entorno/instancia y controles con
evidencia manual por mes. No añade rutas HTTP ni permisos. UUID estables por mes
recuperan checkpoints verificados; cambiar controles con el mismo UUID se rechaza.
Una nueva revisión de fuente necesita un UUID de lote nuevo.

Cada mes confirma su propia transacción. Sólo todos los markers confirmados
permiten Completed global; falta de control produce Incomplete, nunca cero. Meses
ya publicados sobreviven retry/reinicio sin otra generación. `changed_months`
selecciona particiones anterior/nueva; `reprocess_changed_snapshots` vuelve a leer
sus fuentes. No modifica fuentes, resuelve revisiones conflictivas ni promete
atomicidad entre meses. La semántica completa de correcciones sigue pendiente.

La tabla local 0022conserva diez columnas del briefing y cuatro de linaje adicionales:
run_id,calculation_version,source_manifest_hash,publication_generation. Es una
desviación de esquema explícita, no la tabla literal de diez columnas.

## Contrato mensual normalizado y revisiones de fuente

Nueva0024conserva la tabla14columnas como archivo_legacy, copiaUUID/valores a la
tabla mensual exacta10columnas y separa linaje. Rechaza publishers activos y
downgrade poblado. Sólo se aplica mediante operación de migración autorizada; esta
entrega valida bases desechables. Publisher/lector mantienen atomicidad/linaje.

El desarrollador ratificó explicit-source-hash-v1 para correcciones sintéticas.
Controles pueden llevar cadena revisions y projected_expected por clínica. Cada
revisión referencia source_run_id/semantic_key/from_hash canónicos verificados y
evidencia. Sólo coste de entrada coherente,fechaUTC,clínica del mismo país y
departamento aprobado pueden cambiar. No se escribe Inventory/telemetry. Ambos
meses requieren la misma cadena/control manual; un snapshotRO/RR revalida fuentes
antes de publicar proyección. Una fuente nueva exige ancla canónica fresca. Falta
de hash/ámbito/cobertura/mes produceIncomplete. Sin anulación/reembolso/FX ni cambio
de cantidad/tipo. Controles sin revisiones mantienen serialización/hash anteriores.

## Actividad del worker y cancelación

El dispatcher renueva su reserva PostgreSQL cada 30 segundos mediante reloj de
base y CAS por entorno/UUID/token/estado, sólo mientras sigue vigente. Se conservan
los plazos de 120 segundos para manual y 600 para Prefect local. Nunca renueva un
token sustituido o caducado. La renovación tiene un límite de 10 segundos. Un fallo de renovación cancela el trabajo cooperativo
local; el resultado del executor no certifica Completed. No añade campos HTTP,
migraciones ni registros de auditoría.

La cancelación detiene trabajo y renovación. La recuperación consulta el marker
confirmado y libera sólo el token propio vigente: Completed si hay publicación,
Pending si debe retomar el mismo UUID/checkpoint. En el tercer intento queda
Failed/RETRIES_EXHAUSTED para evitar Pending sin intentos disponibles. Si la base no responde, se espera
la caducidad. Se mantiene el límite de intentos. Es cancelación cooperativa, sin
promesa de detener código bloqueante o procesos remotos; las transacciones y el
fencing de publicación siguen siendo controles separados.

El calendario ratificado sigue limitado a 2027. Otros años bloquean programación
nueva, pero no la recuperación de solicitudes registradas. Sin SLA de producción,
deployment compartido, Cloud, pacientes ni escritura de fuentes.

La suite backend completa aislada incluye `tests/test_business_liveness.py` y
las pruebas existentes de Prefect real. Usar sólo el harness sintético tmpfs con
una instancia nueva por ejecución completa; nunca una base operativa compartida
o poblada. Plan y evidencia T14: `docs/specs/business-performance-pipeline/liveness-*`.

## Correlación durable con Prefect y diagnóstico de operador

La nueva0025 añade `reporting.pipeline_executions` y el timestamp nullable
`pipeline_requests.heartbeat_at`. Claim y renovación usan reloj PostgreSQL y la
misma transacción. Las reservas anteriores quedan sin timestamp; no cambia el
DTO HTTP. Downgrade rechaza perder registros de ejecución o heartbeat. Se valida
únicamente en bases QA desechables, sin migrar el entorno compartido.

Cada flow local registra su UUID real de Prefect antes de las tres tasks y una
observación terminal categórica. El mismo UUID externo no se duplica; otras
ejecuciones del mismo run de negocio se conservan separadas. No guarda payload,
actor, token del worker, pacientes ni mensajes de excepción libres. Es metadata
operativa, sin sustituir auditoría legal ni certificar la publicación.

Desde el límite de operador local, importar `inspect_run` de
`healthcore_business_performance.observability` e invocar:

```python
await inspect_run(factory, run_id, environment="test", country="US")
```

Exige ambos ámbitos; otro ámbito devuelve None. Combina checkpoints verificados
y marker para fase, conteos, versiones/hashes, generación, heartbeat/lease y
ejecuciones Prefect históricas con estados/tiempos. Sin eventos, controles crudos,
actor o conexiones. Completed exige marker; metadata falsa queda Unconfirmed.
Running con lease caducado indica bloqueo, sin inventar una transición después
de una caída. Cancelación libera sólo el worker vigente y cierra sus observaciones
Running en la misma transacción. Una publicación ya confirmada conserva autoridad
aunque falle la observación de una ejecución.

No añade rutas HTTP, permisos, Cloud, dashboard compartido, alertas SLA ni política
de retención de producción. Calendario sintético ratificado 2027 conservado. Las
pruebas incluyen replay/gap/cancelación con Prefect real y diagnóstico tras reinicio.

## Cierre técnico de Parte2

WORKER_INTERRUPTED interno se traduce al valor público existente
STORAGE_UNAVAILABLE. La solicitud cancelada se consulta Pending/HTTP200, sin
ampliar el contrato cerrado RunStatus. La metadata Prefect conserva el detalle
interno de interrupción.

Aceptación final: roster sintético explícito de12 clínicas (9US/3UK), backlog de
dos meses, actividad en días equivalentes y gaps de captura. Los histogramas
diarios son evidencia QA, sin detector automático de anomalías ni SLA de latencia
de ingesta. Fuentes, reporte de telemetría y DTO públicos conservados. Ver matriz
de aceptación Parte2 y preparación de Parte3 en el expediente SDD.

## Parte3: subflows y pack mensual

El coordinador invoca extract_subflow, transform_subflow y load_subflow. Cada
hijo recibe sólo el UUID de negocio y delega en una task existente. Se conservan
reintentos/timeouts y contratos durables; los hijos no añaden otra capa de retry
ni persistencia de resultados. Cobertura inválida propaga Incomplete. El padre
consulta el marker PostgreSQL después del hijo de carga: un hijo Completed no
certifica una publicación. Replay recupera el marker sin nueva generación.

Prefect registra relaciones padre/hijos; PostgreSQL conserva la correlación del
coordinador. Sin migraciones ni campos API nuevos. inspect_run sigue recuperando
checkpoints y marker verificados; cancelación mantiene lease/CAS y metadata.

Desde el operador local confiable, board_pack.prepare_board_pack(factory,"test",
month_start) formatea la respuesta del servicio mensual completo en Markdown.
render_board_pack(report) sólo formatea, sin certificar publicación. Incluye mes
y cuatro KPI por clínica, con tablas US/USD y UK/GBP separadas y Decimal exacto.
Falta de publicación de un país, moneda incoherente, clínica duplicada o mes
inválido impiden un pack válido. Sin sumar monedas ni incluir eventos/actores/secretos.

Devuelve texto: no instala exportador automático, UI, ruta, permiso o integración
externa. El llamador decide explícitamente dónde guardar/compartir. Ejemplos y
pruebas sintéticos; contratos públicos/calendario2027 conservados. Push y PR
conjunta Parte2/Parte3 se mantienen para el final.

## Incremento sintético vigente de resiliencia — 2026-12-30

La migración0026 añade diagnósticos operacionales separados y conserva tabla
mensual y DTO públicos. El dispatcher manual del lifespan usa Prefect con
manual_only; solicitudes programadas siguen opt-in en el runner local. Se
conservan los guards development/test, PostgreSQLloopback y Prefectprivado.
La task de cálculo cachea agregados por contenido/versiones con índice regional
persistente entre servidores efímeros. Fallos de evaluación opcional se registran
aparte y conservan publicaciones válidas. El README bilingüe del pipeline explica
BPP_CACHE_DIRECTORY, BPP_COUNTRY, límites de origen y comandos CLIraíz. Los textos
anteriores de persistencia/despacho son historia de incrementos; no autorización
clínica ni de producción.

Prefect manual se ejecuta fuera de ASGI con loop/pool DB independientes para la
misma URL de la factory. La cancelación cooperativa termina antes de recuperar
la reserva; sólo se cierra el servidor efímero propio. El conteo procesado usa
un checkpoint de país/entorno/ventana coincidentes tras fallos posteriores.
## Cierre vigente de meses manuales

Las solicitudes manuales y la CLIraíz admiten meses UTC cerrados de otros años
mediante una política interna explícita de validación de fuente. Body, DTO,
permisos, ventana manual de dos meses y backfill se conservan. Scheduler de festivos
y adaptadores avanzados de revisión/lotes mantienen su alcance anterior. Las
afirmaciones anteriores de ejecución manual sólo2027son historia. Ver README del
pipeline y revisión de cierre Parte2 para CLI–SQL–HTTP con reloj real y regresión.

## Consumidor mensual del backoffice

El GET mensual existente se consume desde `/next/reporting` del backoffice Next.
El proxy habilita sólo esa lectura de reporting; la vista no expone disparo ni
estado. Se conservan DTO, errores, `private, no-store` y política firmada de
lectura direction/compliance con ámbitos US y UK. La página formatea valores
clínica-mes persistidos; no ejecuta ETL ni calcula KPI. Ver desde la raíz
`data/pipelines/PIPELINE_PRODUCTION_REPORT.md` para la validación sintética
CLI/SQL/HTTP/dashboard.
