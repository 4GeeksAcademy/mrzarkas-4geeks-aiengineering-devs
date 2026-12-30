# Business Performance Data Pipeline — diseño reconciliado

## Ubicación vigente tras el traslado del ETL

Referencia del cambio: main, baseline `ebcd8b8`. Los estados anteriores de
implementación local/PR pendiente son historia: Partes2/3 integradas por PR9.
El incremento actual sitúa la única implementación ETL en
`data/pipelines/business_performance/src/healthcore_business_performance/`.
HTTP permanece en `services/central-api/app/reporting/`, el módulo de reporting
de la API central equivalente a `services/reporting/`; no se crea otro servidor.

| Endpoint | Función importada del paquete en data/pipelines | Ejecución |
|---|---|---|
| GET `/reporting/monthly-clinic-supply-performance` | `requests.monthly_pack` | Lee publicaciones completas; no ejecuta ETL |
| GET `/reporting/pipeline-runs/latest` | `requests.run_status` | Consulta el estado durable |
| POST `/reporting/pipeline-runs` | `requests.submit` | Registra la solicitud y devuelve202; el worker usa `jobs.process_once` y `orchestration.business_performance_flow` |
| GET `/reporting/pipeline-runs/{run_id}` | `requests.run_status` | Polling del mismo contrato |

El adaptador `app.reporting.service` sólo convierte errores del pipeline a HTTP.
Extracción/cálculo/carga, subflows, recuperación, calendario y backfill viven en
el paquete de data. Los modelos/contratos de origen siguen compartidos en la API;
los adaptadores reciben su factory de conexión y el runner local conserva la
configuración existente. Hatch incorpora el paquete a la rueda de la API;
Docker y pytest incluyen su ruta. Sin nueva dependencia, tabla, contrato HTTP,
PHI, migración compartida ni deployment. Mismos KPI, Decimal, idempotencia y marker.
La revisión y evidencia de este incremento están en
[etl-relocation-review](../../docs/specs/business-performance-pipeline/etl-relocation-review.md).

Actualizado 2026-12-28,Europe/Madrid. Rama feature/business-performance-pipeline-design, HEAD b5d0fd3 con main 576801f. Parte 1 documentada; Parte 2 local/parcial/sin commit; Parte 3 pendiente. Fuente normativa: healthcore-BRIEFING.md original; negocio CONTEXT/AGENTS. SDD: docs/specs/business-performance-pipeline/{spec,plan,tasks}.md. El diseño inicial 1e419e4 y su revisión se conservan en Git como historia.

[Spec](../../docs/specs/business-performance-pipeline/spec.md) · [Plan](../../docs/specs/business-performance-pipeline/plan.md) · [Tareas](../../docs/specs/business-performance-pipeline/tasks.md) · [Estado](../../docs/specs/business-performance-pipeline/implementation-readiness.md).

Esta reconciliación sólo actualiza documentación. Los apartados describen código observado o contrato objetivo de forma explícita; no conceden permisos ni ejecutanETL. Estado y evidencia: implementation-readiness.md; revisión vigente: reconciliation-review.md del expediente.

## 1. Executive Summary

El Monthly Clinic Supply Performance Report permite comparar gasto, consumo, stockout crítico y caducidad entre clínicas, con una fila clínica-mes UTC y USD/GBP separados, para la Dra. Sandra Okonkwo y Claire. El objetivo es disponibilidad el primer día laborable siguiente; no sustituye el informe ejecutivo semanal general de CONTEXT ni contiene pacientes.

Las fuentes canónicas y el reporte técnico ya están integrados en Git. Extracción, cuatro KPI, publicación mensual, API y Prefect existen como implementación local sintética sin commit. Parte 2 sigue parcial: correcciones completas, aceptación exacta y límites de operación no están cerrados; el backfill interno multimes está implementado. Parte 3 queda pendiente. Este cambio sólo reconcilia documentación.

## 2. Current State / Estado Actual

### Respuesta del reporte técnico y brecha de negocio

El reporte existente `GET /telemetry/report` devuelve `period` y tres series en
`metrics`: `events_per_day` (volumen diario de eventos), `error_rate_by_type`
(tasa de errores por tipo) y `api_latency_per_day` (latencia API por día).
`app/telemetry/report.py` delega estas consultas en `analysis.py`. Ingeniería
puede revisar actividad, errores y rendimiento; este reporte no entrega los
cuatro KPI mensuales de suministros por clínica y país.

La pregunta pendiente de la Dra. Sandra Okonkwo y Claire es: **¿cuánto gastó cada
una de las 12 clínicas este mes en suministros, cuántos eventos de consumo
registró y qué frecuencia de stockouts críticos y riesgo de caducidad tuvo?**
El Monthly Clinic Supply Performance Report responde mediante una fila por
clínica-mes, con USD y GBP separados. Requiere el pipeline dedicado descrito
aquí; no amplía ni modifica el reporte técnico existente.

### Git y evidencia

Diseño original 1e419e4 sobre baseline 6919c36 del 16 de diciembre. Telemetría se cerró en main 576801f por PR4–8; el merge b5d0fd3 incorpora esa base en feature/business-performance-pipeline-design. La revisión original delivery-review.md es histórica. Estado vigente en docs/specs/business-performance-pipeline/implementation-readiness.md.

| Capacidad | En Git / local | Evidencia y límite |
|---|---|---|
| API central y backoffice | Integrados | services/central-api y uis/backoffice; no segundo servicio |
| Captura/almacenamiento | Integrados | Validación individual, ACK posterior a commit, tabla de ocho columnas e índices |
| Identidad/recepción | Integradas | Ledger/received_at/hash desde 0015; recepción histórica desconocida permaneceNULL |
| Cuatro fuentes y campos | Integrados | Contratos1.4/productores/0016; coste, clínica, país, departamento y lote; no alias silencioso de legacy1.3 |
| Entrega de suministros | Integrada | Outbox/0017 y scanner/checkpoint/0018; no certifican cobertura mensual por sí solos |
| Reporte técnico | Integrado | app/telemetry/report.py,analysis.py y GET/telemetry/report; separado del mensual |
| Manifiesto/extracción | Locales | source_closure.py y reporting/extraction.py/0019–0020; controles sintéticos explícitos |
| Cuatro KPI/publicación | Locales | metrics/transformation/publication y 0021–0022; Decimal/hash/marker/fencing |
| Reporting/manual/poll | Locales | reporting/router/service/jobs/policies y 0023; cuatro operaciones,202 durable |
| Prefect/scheduler | Locales | Tres tasks,CLI, cron15 0 1 * *; sólo 2027, sin Cloud/deployment compartido |
| Correcciones/subflows | Parcial / pendientes | T13 yT18; no cierre completo deParte2 |

Nueva evidencia de telemetría:898 PASS/0 skips y 84 checks del 28 de diciembre; el merge de rama pasó85 checks. Evidencia del pipeline:983 tests/0 fallos/0 errores/0 skips del 18 de diciembre, inspeccionada y no reejecutada aquí. Cinco XML locales conservan fallos históricos; su nombre no implicaPASS.

### Discrepancias que se conservan explícitas

1. La documentación inicial decía que faltaban eventos, coste y reporte: describe la baseline, ya superada técnicamente. Los IDs y criterios del diseño se mantienen.
2. El briefing pide services/reporting; el paquete local app/reporting mantiene FastAPI central. data/pipelines/business_performance contiene guía del runner; no hay ETL duplicado en data/process.
3. El briefing fija tabla y cuatro KPI. El objetivo normativo tiene diez columnas y clinic_id TEXT. La tabla local0022 añade run_id, calculation_version, source_manifest_hash y publication_generation; es una desviación que la reconciliación anterior no reflejaba.
4. Calendario/departamentos/lotes/reapertura se ratificaron para prototipo sintético; no se presentan como aprobación empresarial real. Calendario 2027 no soporta año actual 2026 ni 2028.
5. Memory Bank/README y revisiones antiguas contienen rutas/estados históricos; no se editan ni se usan para negar código existente.
6. El briefing original está sin seguimiento, con autorreferencia/enlace español ausente; se conserva intacto. No se atribuye a Claire un cargo/aprobación distinto de CONTEXT.

## 3. Business Purpose & KPI Contract

**Producir para la Dra. Sandra Okonkwo y Claire el Monthly Clinic Supply Performance Report, mensual y disponible el primer día laborable siguiente, con Supply Cost per Clinic, Supply Consumption Volume, Critical Stockout Frequency y Expiry Risk Count, alimentados exclusivamente por costes de inbound_order_created y recuentos de outbound_order_created, stock_threshold_triggered y supply_expiry_flagged.**

| KPI | Definición / fórmula | Unidad | Dimensiones / granularidad | Fuente / campos requeridos | Periodicidad / incompletitud |
|---|---|---|---|---|---|
| Supply Cost per Clinic | Gasto de compra mensual: SUM(total_cost) de entradas canónicas | USD US / GBP UK | clinic_id, country, mes UTC; sin FX | inbound_order_created: eventId, event_time, clinic_id, country, total_cost, currency | Mensual; coste ausente invalida partición, nunca se sustituye por cero |
| Supply Consumption Volume | Número de hechos de consumo, COUNT(eventId deduplicado), no unidades físicas | eventos | Clínica-mes; reconciliación interna por department | outbound_order_created: identidad/tiempo/clínica/país, department | Mensual; cobertura/departamento desconocido bloquea completitud |
| Critical Stockout Frequency | Número de cruces bajo mínimo, COUNT(eventId canónico) | episodios de cruce | Clínica-mes/país | stock_threshold_triggered: identidad/tiempo/clínica/país, episode_id, item_id | Mensual; una emisión por cruce; no cuenta cada sondeo bajo umbral |
| Expiry Risk Count | Número de lotes distintos marcados ese mes, COUNT(DISTINCT lot_id) por clínica, según D03 sintética | lotes | Clínica-mes/país | supply_expiry_flagged: identidad/tiempo/clínica/país, lot_id | Mensual; no inventar fecha ni umbral de proximidad; fuente debe definir flag |

Grain exacto: una fila por `(clinic_id, month_start)`; country es atributo validado y currency coincide, US/USD o UK/GBP. `month_start` primer día calendario UTC; ventana `[month_start 00:00 Z, siguiente mes 00:00 Z)`. No convertir ni sumar USD+GBP. Para todos los KPI cero sólo si hay cobertura positiva completa sin actividad; si faltan datos se conserva última publicación válida y se muestra estado incomplete/stale por metadatos del run, sin insertar ceros engañosos.

| KPI | Fuente actual | Límite |
|---|---|---|
| Coste | inbound_order_created con total_cost/currency inmutables | Datos históricosNULL impiden completar |
| Consumo | outbound_order_created con department/clinic_id | Reconciliación y cobertura explícitas |
| Stockout | stock_threshold_triggered con episodio canónico | Un cruce por episodio |
| Caducidad | supply_expiry_flagged con lot_id/expiry_date | Lote positivo0..30 dUTC y una observación clínica/lote/mes |

## 4. Data Sources & Extraction Contract

Fuente KPI única: telemetry_events y los cuatro event_type del briefing. La extracción local lee un snapshot REPEATABLE READ READ ONLY; Inventory y controles sólo verifican cobertura/actividad. Nunca escribe fuente, usa tablas de pacientes ni introduce otro KPI.

### Formato de llegada y frecuencia de actualización

Los productores de suministros generan eventos JSON con `eventId`, `timestamp`
con zona horaria, `schemaVersion: "1.4.0"`, `event_type` y `properties`. Los
campos de dominio de `properties` incluyen `clinic_id`, `country`,
`environment` y las identidades de movimiento, episodio o lote según el tipo.
Las entradas incorporan `unit_cost`, `total_cost` y `currency`; los consumos,
`department`. Los costes se serializan como texto decimal exacto. No se incluyen
identificadores de pacientes ni PHI.

El mapper persiste filas PostgreSQL en `telemetry_events` con `id`, `timestamp`,
`service`, `event_type`, `level`, `value`, `message` y `tags` JSONB. Para eventos
de suministros, `tags` conserva las propiedades permitidas, `eventId` y
`schemaVersion`; el coste se obtiene de `tags.total_cost`, no de `value`.
`telemetry_ingestion` mantiene por separado identidad, hash y `received_at`.
El extractor recibe filas SQL de un snapshot consistente y reconstruye la
representación normalizada de la tabla siguiente; no consume un CSV ni un
payload arbitrario de pacientes.

| Origen / proceso | Frecuencia observada o propuesta | Significado |
|---|---|---|
| Entradas, consumos y cruces de umbral | Por operación de dominio confirmada | El outbox se registra en la transacción del movimiento; sólo la activación del episodio genera el stockout |
| Publicación del outbox | Worker local habilitado: ciclo de sondeo de 1 segundo, hasta 20 eventos por región en cada lote | Inserta en telemetría tras validación y confirma almacenamiento después del commit; reintentos pueden retrasar la llegada |
| Caducidad | Observación al cambiar suministros y scanner regional paginado; tras completar el recorrido, espera de 60 segundos | Emite banderas canónicas por clínica/lote/mes; un ciclo no demuestra cobertura mensual completa |
| Extracción del pipeline mensual | Ejecución programada propuesta el día 1 a las 00:15 UTC, o solicitud manual/backfill | Lee el mes del hecho mediante `timestamp`; es independiente de la frecuencia de llegada de eventos |

La fuente se actualiza por eventos, no mediante una entrega mensual única. Los
intervalos anteriores describen el runtime local cuando está habilitado, no un
SLA de ingesta. Un cliente offline o un fallo del publicador puede entregar hechos
tardíos; `received_at` no cambia su mes de negocio. La ausencia de filas no prueba
actividad cero: la publicación mensual exige controles de cobertura reconciliados.

| Campo normalizado | Semántica |
|---|---|
| source_instance / environment | IdentidadUUID y development/test confiables, no derivadas de jurisdicciónNULL |
| source_row_id / event_id / semantic_key | Fila, identidad de evento y hecho canónico deduplicado |
| event_time / snapshot_at | Mes UTC del hecho y tiempo real del snapshot; received_at no decide el mes |
| event_type / schemaVersion | Uno de cuatro tipos y versión1.4; legacy sin metadatos no se reconstruye |
| clinic_id / country | Catálogo sintético y país históricoUS/UK |
| department | Obligatorio para consumo y reconciliación departamental |
| total_cost / currency | Decimal textual exacto de entrada, USD/GBP por país; no precio actual ni float |
| episode_id / product_id / lot_id | Identidades de suministros según tipo, no personas |
| input/control/policy hashes | Integridad, versión y trazabilidad separadas |

D05: snapshot completo regional/mensual y comparación de entradas; no asumir CDC.0019 persiste cierre y 0020 reserva corrida/manifiesto/entradas en un commit; replayUUID/parámetros recupera checkpoint verificado. Extracted es checkpoint, no publicaciónCompleted. Incomplete no produce entradas utilizables ni ceros. Cambios se detectan con compare_snapshots/snapshot_difference; corregir ambos grupos y multimes sigueT13.

Ledger/outbox/scanner no bastan para certificar un mes. SyntheticClosureControl declara catálogo, cobertura y denominadores de las fuentes; se registra sólo por operador/QA, sin rutaHTTP. Ausencia o conflicto ->Incomplete. No existe emisor operativo automático de doce clínicas reales. Datos históricos borrados/NULL no se inventan. El scan materializa datos regionales: paginación/caps/benchmarks de operación real pendientes.

## 5. Pipeline Architecture

ETL en `data/pipelines/business_performance/src/healthcore_business_performance`, incluido en el runtime instalado de la API; funciones puras y adaptadores IO separados. No warehouse, broker, segundo servidor ni datasets sobre raw.

```mermaid
flowchart LR
  S[(telemetry_events)] --> E[Extraction: snapshot read only y manifiesto]
  C[Control de cobertura de suministros] --> E
  E --> T[Transformation: validar, deduplicar y agregar clínica mes]
  T --> L[Loading: staging y publicación transaccional]
  L --> D[(reporting.monthly_clinic_supply_performance)]
  E --> R[(reporting.pipeline_runs y linaje)]
  T --> R
  L --> R
  D --> A[app.reporting: consulta autorizada]
  F[Prefect business_performance_flow] --> E
  F --> T
  F --> L
```

| Decisión | Estado / responsabilidad |
|---|---|
| D01 fuente canónica/coste | Integrada en telemetría; supply_schemas/productores |
| D02 grain/departamento | Sintética ratificada; metrics mantiene fila clínica-mes |
| D03 lotes/episodios | Sintética ratificada; hechos únicos, no sondeos duplicados |
| D04 módulo central | app.reporting local; equivalencia física documentada |
| D05 snapshot/manifiesto | source_closure/extraction locales |
| D06 staging/publicación | transformation/publication locales y marker atómico |
| D07 exclusión/fencing | publication/jobs locales |
| D08 contratos/subflows | TasksUUID-only y cálculo reutilizable; evoluciónParte3 pendiente |
| D09 calendario/reapertura | Perfil 2027/dos meses ratificado; correcciones completas pendientes |

metrics.py contiene cálculo puro; extraction/transformation/publication los adaptadores; orchestration/local_runner delegan sin serializar datos ni conexiones. Routers registran/leen fuera delETL. El diseño original de código bajo data/process era conceptual: no se crea ni traslada un árbol para aparentar esa ruta.

## 6. Destination Schema & Data Contracts

DDL del briefing implementado por nueva0024: diez columnas, clinic_id TEXT y unicidad clínica-mes. La versión0022con cuatro campos adicionales queda conservada como tabla_legacy; el linaje se copia a una auxiliar. Se valida copia poblada y continuidad del publisher, sin modificar0022.

```sql
CREATE SCHEMA IF NOT EXISTS reporting;
CREATE TABLE reporting.monthly_clinic_supply_performance (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  clinic_id text NOT NULL,
  country text NOT NULL,
  month_start date NOT NULL,
  total_supply_cost numeric NOT NULL DEFAULT 0,
  supply_consumption_count integer NOT NULL DEFAULT 0,
  critical_stockout_count integer NOT NULL DEFAULT 0,
  expiry_risk_count integer NOT NULL DEFAULT 0,
  currency text NOT NULL,
  computed_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (clinic_id, month_start)
);
```

Upsert reemplaza totales, no suma incrementos, y conservaUUID. La calidad verifica país/moneda, primer día y overflow antes de publicar; NUMERIC mantiene precisión.0019 cierre;0020 pipeline_runs/inputs;0021 transformations/outputs;0022 window_locks/publications/state/destino;0023 requests/controles server-only. Input y output son checkpoints inmutables; markerCompleted es prueba del commit de publicación. Nunca volcar tags/payload arbitrarios.

## 7. Idempotency & Deduplication

**Estado observado:** Dedup/publicación implementadas localmente; la selección de ambos grupos y el backfill interno multimes están disponibles; la corrección/precedencia de fuentes sigue pendiente. El texto siguiente conserva el contrato objetivo.

### 7.1 Source deduplication

Clave `(source_instance, eventId)`; source_instance regional confiable, no jurisdicción null del payload. Mismo hash canónico = una sola contribución, aunque dos filas tengan distintas PK/observed_at. Hash distinto con mismo eventId = conflicto permanente, no elegir por PK o recepción; bloquear partición y pedir revisión/versionado autorizado. Reemisiones del mismo hecho deben conservar eventId. Nuevas UUID para la misma operación requieren unicidad semántica fuente: entrada/consumo por operation_id, stockout por episode_id y caducidad por lot_id/clínica/mes. Los productores canónicos integrados y el cierre local verifican estas identidades; históricos sin ellas quedan incompletos.

### 7.2 Deterministic aggregation

Clave de salida `(clinic_id, month_start)`; country/moneda de catálogo histórico. Orden estable event_time, eventId; Decimal exacto para coste. Conteos sobre hechos únicos; consumo por departamento debe reconciliar al total de clínica. Stockout cuenta una activación del episodio, caducidad un lote por mes. No generar combinaciones artificiales ni filas para departamentos. Mismo snapshot/versión/configuración = mismos KPI/hash, aun si run_id y computed_at difieren.

### 7.3 Idempotent loading

Staging por run puede cargarse en chunks; no es publicación. Con **1.412 registros calculados, 847 staged y timeout**, comprobar staging persistente y hash, upsert los 1.412 por su PK de staging, completar/reconciliar manifiesto y publicar. Se obtienen 1.412, nunca 2.259. Si timeout ocurrió en COMMIT final, consultar run.status/publication_generation y hash: si Completed, devolver resultado existente; si no hay commit, repetir publicación completa. No confirmar éxito por filas parciales.

D06: transacción única de publicación para conjunto completo solicitado: verificar lock/fence, cobertura, version/hash, upsert reemplazando valores, reconciliar claves esperadas y marcar run Completed/checkpoint/publication_generation en el mismo commit. Cancelación/caída revierte transacción. Diferencias que eliminan grupos no se resuelven con sólo upsert: una clínica activa cubierta sin actividad produce fila cero; retiro/cambio de clínica o desaparición de datos requiere disposición explícita y tombstone/revisión histórica, sin borrado automático de reporting. El ejemplo 1.412 corresponde a backfill, no al tamaño mensual ordinario de 12 clínicas.

### 7.4 Late-arriving events

D09 ratificada para el prototipo: reabrir automáticamente los dos meses calendario cerrados más recientes cuando el manifiesto detecta diferencias, manteniendo estado revised y linaje a corrida sustituida. Periodos más antiguos quedan cerrados para automatismo: alerta y backfill manual autorizado, nunca ignorar definitivamente. Plazo de dos meses es decisión técnica revisable, no requisito del briefing ni garantía de llegada máxima. La corrida vieja no puede sobrescribir generación nueva (§10). Cada publicación revisionada conserva input hash, versión, fecha y parent_run_id. Eventos offline pertenecen a event_time, no mes de flush.

### 7.5 Mutable sources

API de telemetría es append-only, pero propietario SQL puede alterar contenido y no existe updated_at. D05 compara snapshots completos: hash modificado, ID eliminado o evento movido de mes/clínica recalcula particiones vieja y nueva. Mismo eventId con variantes simultáneas es conflicto; corrección aprobada debe tener revisión/precedencia explícita, no last-write-wins ambiguo. Si cambia registro de dominio usado sólo para control, comparar su versión/hash/catálogo histórico también. No prometer captura incremental de mutaciones ni CDC. Retención insuficiente bloquea backfill y obliga a recuperar un snapshot aprobado.

## 8. Observability & Audit Trail

**Estado observado:** Conteos/estado/hash/linaje locales disponibles; heartbeat, correlaciónPrefect y observabilidad completa pendientes. La tabla siguiente es contrato objetivo, no descripción exacta de una sola tabla implementada.

`reporting.pipeline_runs`, contrato propuesto:

| Campo | Tipo | Objetivo |
|---|---|---|
| run_id | UUID PK | Identidad persistente previa al envío a Prefect |
| started_at / finished_at | TIMESTAMPTZ / TIMESTAMPTZ nullable | Tiempos reales de ejecución |
| status | TEXT CHECK | Pending, Running, Completed, Failed, Cancelled, Incomplete |
| records_processed | INTEGER >=0 | Eventos únicos aceptados en transformación |
| error_message | TEXT nullable | Mensaje sanitizado limitado; sin SQL/payload/secretos |
| prefect_flow_run_id | UUID nullable | Correlación de ejecución externa, no PK de negocio |
| requested_at / heartbeat_at | TIMESTAMPTZ | Solicitud y lease/liveness |
| source_instance / country | TEXT | Aislamiento regional validado |
| window_start / window_end | DATE | Meses completos solicitados |
| attempt / parent_run_id | INTEGER / UUID nullable | Reintento/corrección/sustitución |
| phase / snapshot_hash / calculation_version | TEXT | Checkpoints y versión de contrato/cálculo |
| records_read / discarded / loaded / validation_errors | INTEGER >=0 | Volúmenes; discarded no oculta fallos obligatorios |
| watermark_before / watermark_after | JSONB | Referencias de manifiestos completos, sin datos personales |
| publication_generation / output_hash | BIGINT / TEXT | Fencing y confirmación de publicación |
| request_key | TEXT UNIQUE | Idempotencia de solicitud, ámbito y parámetros incluidos |

CHECKs previstos: finish>=start; Completed exige salida/hash/generación/finish/checkpoints, failed/incomplete no avanza watermark. records_loaded=filas de destino, no eventos; reports no suman attempts como actividad nueva. Heartbeat propuesto cada 30 s; vencimiento 120 s configurable, valores a probar. Errores categóricos source_unavailable, coverage_gap, conflicting_event, currency_mismatch, stale_generation.

Ausencia de eventos no demuestra cero: contrastar cobertura y actividad de suministros de la fuente. Ausencia una hora con movimientos reales = gap, alertar sin extrapolar gasto. Burst: comparar histograma event_time con extraction_observed_at; sin ingestion_time sólo puede medirse antigüedad al observar, no latencia exacta de ingesta. Caída diaria: comparar días equivalentes y cobertura; umbrales iniciales requieren calibración, no regla de negocio inventada. Heartbeats del flow no prueban liveness del productor. Intervalos incompletos impiden publicación; mostrar última válida con computed_at/run/status. Linaje event_id → input snapshot → clave clínica-mes → output_hash → run/version/generación; no exponer IDs de evento en endpoint ejecutivo.

## 9. Failure Handling & Recoverability

**Estado observado:** Checkpoints/marker y recuperación locales; los escenarios completos de cancelación/operación todavía requieren aceptación.

| Fallo | Conducta / recuperación persistente |
|---|---|
| Extracción/DB caída | Retry transitorio acotado; si snapshot no completo descartar su checkpoint, repetir snapshot consistente; destino previo intacto |
| Transformación validación permanente | Failed/Incomplete con códigos y conteos; no retry ciego, no reemplazar coste ausente con cero; corregir fuente aprobada y nueva corrida |
| DB cae tras transformación | Snapshot/output staged verificados persisten; si staging no fue durable repetir cálculo del snapshot guardado; no depender de RAM |
| Carga parcial | Completar staging idempotente; no lectura pública antes de publicación atómica |
| COMMIT ambiguo | Reconectar y comprobar run/generación/hash; Completed es confirmación durable; de lo contrario reintentar transacción con nuevo fence válido |
| Supabase/PG inaccesible | Mismo fallo de conector; no fallback entre países/proveedores; publicar alerta operativa fuera del canal fallido |
| Cancelación | Mark Cancelled tras rollback; expirar lease con fence; checkpoints completos pueden reusarse por nueva corrida explícita |
| Fuera de orden/offline | Reconstruir por event_time y snapshot, ventanas §7; no avanzar cursor de recepción inexistente |

Checkpoints válidos: Extracted sólo tras snapshot+manifest completos persistidos y hash confirmado; Transformed sólo tras staging completo/reconciliado/versionado; Loaded/Completed sólo tras commit de publicación+run+watermark. Phase textual sola no prueba datos durables. Reintentos propuestos: 3 intentos total para errores transitorios con backoff 5/20 s y jitter; permanente sin retries. Timeout no prueba rollback; aplica consulta de confirmación. Un worker reiniciado localiza run_id y checkpoints en PG; si Prefect perdió estado recupera desde reporting.

## 10. Concurrency Control

**Estado observado:** Leases/fencing/arbitraje locales disponibles; conservar carreras y límites como criterios de aceptación, no permisos operativos.

D07: identidad de corrida independiente de ventana; exclusión por `(source_instance, country, month_start)`, todas las clínicas del país, adquirida atómicamente en `reporting.pipeline_window_locks` con UNIQUE/PK de esa clave. Lease con owner_run_id, expires_at y fencing_token monotónico. Adquirir/renovar con transacción y compare-and-swap; nunca check previo seguido de INSERT sin protección. Backfill adquiere todos los meses en orden ascendente; si falla uno no publica conjunto parcial.

Programada/manual/retry/backfill con ventana solapada: misma request_key y parámetros = corrida existente; clave reutilizada con parámetros distintos =409. Otra corrida solapada =409 o espera programada acotada, no ETL paralelo de la misma ventana. No colisión entre US y UK en instancias legalmente separadas. Cada publicación bloquea fila de lock FOR UPDATE, comprueba propietario/fence y obtiene generación mayor; worker antiguo no puede escribir tras lease recuperado. Recalcular dentro de lock a partir de snapshot fresco; staging previo sólo se reusa si hash y generación base siguen vigentes.

Liberación por propietario tras commit/rollback; proceso muerto → expiración y recuperación transaccional con token aumentado. Si worker viejo reanuda pierde CAS y aborta. Heartbeat no modifica las tablas negocio. Prefect concurrency limit sirve como optimización, no sustituye guard DB. Lecturas fijan una publicación por país/mes en snapshot; endpoint devuelve todos los países sólo cuando ambos tienen generación mensual completa (o 503 con estado incomplete), sin presentar un pack global parcial. No transferencia sanitaria internacional: agregados de suministros requieren igualmente aprobación de arquitectura y acceso; jurisdicciones no se mezclan por defecto.

## 11. Prefect Orchestration Design

Implementación local: business_performance_flow(run_idUUID) carga la solicitud durable desde reporting; no serializa conexiones, controles ni eventos en parámetros. Prefect 3.9.5 y reporting-orchestrate están en dependencias/CLI locales. Persistencia de resultados, cache,analytics/logsAPI desactivados para este runtime; sólo development/test y PostgreSQLloopback.

| Task real | Delegación | Retry / timeout local |
|---|---|---|
| extract_task | extract_business_events y checkpoint | Transitorio3 intentos total;60 s |
| transform_task | transform_business_metrics y output | Transitorio3 intentos total;30 s |
| load_task | publish_business_metrics y marker | Transitorio3 intentos total;60 s |

UUID-only y resultado persistido evitan confiar en estadoRAM/Prefect. Sin cobertura el flowFailed y runIncomplete; Completed exige marker. Guard de último intento sin publicación corregido y verificado en evidencia18 de diciembre. Worker usa claim 600 s con executor,120 s manual y hasta3 intentos durables. Heartbeat/correlación/cancelación completas siguen criterio pendiente.

Scheduler local opt-in: cron15 0 1 * *,UTC, dos meses cerrados y catch-up idempotente. Calendario público ratificado sólo 2027; plazo sintético09 UTC del primer laborable más tempranoUS/UK. No soporta año actual 2026 ni 2028. Manual y scheduled compiten por ventana durable. Fuente sin control permaneceIncomplete.

Deployment/Blocks/work pools compartidos, SLAalarms y Cloud permanecen propuestas, no implementadas. RunContext/SnapshotRef/OutputRef del diseño original son contratos conceptuales; el runtimeUUID-only reutiliza IO/cálculo sin exponer secretos. Parte 3 puede evolucionarlos tras aceptación.

### Prefect Blocks propuestos: configuración y credenciales

Para un futuro deployment aprobado se propone separar configuración no secreta
y credenciales por entorno, país y finalidad. Los nombres siguientes son plantillas
de diseño, no Blocks creados ni conexiones concedidas:

| Nombre propuesto | Tipo conceptual de Block | Contenido y uso |
|---|---|---|
| `healthcore-{environment}-{country}-source-reader` | Secret | DSN PostgreSQL de una identidad de sólo lectura para telemetría y controles autorizados; lo resolvería `extract_task` dentro del proceso worker |
| `healthcore-{environment}-{country}-reporting-writer` | Secret | DSN PostgreSQL con escritura limitada a reporting; lo resolverían las etapas que persisten checkpoints y `load_task`, sin permiso de escritura en telemetría |
| `healthcore-{environment}-{country}-pipeline-config` | JSON de configuración | País, entorno, versión de cálculo/política, referencias a los dos Blocks secretos y parámetros técnicos aprobados de retry/timeout; sin credenciales ni eventos |

PostgreSQL es la alternativa autorizada a Supabase; no se requiere un Block ni
SDK de Supabase. La credencial de lectura de la API se gestionaría fuera del
worker y separada de sus Blocks. Los DSN secretos se cargarían durante la
ejecución, sin serializarlos en parámetros, resultados, logs ni documentos.
Las credenciales US/UK no son intercambiables y un fallo no habilita fallback
internacional. El acceso a estos Blocks se limitaría al worker autorizado de
cada entorno y región.

El prototipo actual usa configuración local existente y mantiene los guards de
Prefect local/entorno sintético; no crea ni carga estos Blocks. Esta propuesta
requiere revisión de permisos y configuración antes de su implementación y no
autoriza Cloud, despliegues compartidos, datos reales ni cambios de infraestructura.

## 12. Application Integration

Cuatro operaciones locales en services/central-api/app/reporting, registradas en FastAPI existente: tres del briefing y polling. El adaptador service delega en requests del paquete data/pipelines y su worker jobs ejecuta el ETL fuera del router. No cambiar ni duplicar el reporte técnico/telemetría. La tabla conserva el contrato objetivo; ejecución manual actual acepta una sola ventana mensual cerrada y backfill de un mes, no multimes.

Matriz local: lectura direction/compliance requiere ambos países firmados; status añade technology/admin; run technology/admin; backfill admin. JWTjurisdiction_ids existente, sin emisión/auth global nueva. GETlee una generación completa consistenteUS/UK y no disparaETL; POSTdev/test devuelve 202 tras registro durable. Sin control interno hayIncomplete. Producción no habilitada. Identidades operativas separadas y gobernanza real pendientes.

| Endpoint | Request / parámetros | Response / códigos / delegación |
|---|---|---|
| GET `/reporting/monthly-clinic-supply-performance` | Sin body; month_start opcional YYYY-MM-01, defaults mes más reciente completo para ambos países; filtros adicionales fuera de v1 | 200 `{month_start, clinics:[{clinic_id, country, total_supply_cost, supply_consumption_count, critical_stockout_count, expiry_risk_count, currency}]}` exacto del briefing; repositorio lectura, no ETL. 401/403, 422 fecha, 404 sin mes publicado, 503 pack incompleto/fuente de lectura caída |
| GET `/reporting/pipeline-runs/latest` | Sin body; consulta run más reciente visible; country opcional validado | 200 `{run_id, status, started_at, finished_at, window_start, window_end, records_processed, records_loaded, calculation_version, error_code}`; reporting status/repository. 401/403, 404 ninguno, 422 filtro, 503 DB |
| POST `/reporting/pipeline-runs` | Header Idempotency-Key; body `{month_start, month_end?, country, mode}`; month_end exclusivo default siguiente mes; manual/default; backfill permiso adicional; límites rango/config | 202 `{run_id, status:'Pending', status_url:'/reporting/pipeline-runs/{run_id}'}`, Location; service registra solicitud durable y delega dispatcher/deployment. 401/403, 409 clave distinta o lock solapado, 422 fecha/rango, 503 no puede persistir solicitud |
| GET `/reporting/pipeline-runs/{run_id}` | UUID en ruta, sin body | 200 mismo contrato de estado; 404 inexistente/no visible, 401/403, 422 UUID, 503 DB; permite polling de 202 |


Decimal JSON numérico sin float, errores seguros/no-store y campos desconocidos rechazados se prueban en evidencia previa deAPI. OpenAPI parcial del expediente no sustituye contrato completo/tipos54 operaciones. GET/telemetry/report y analysis.py ya existen en Git y se preservan.

## 13. Data Quality & Acceptance Criteria

Requisitos EARS completos/prioridades/fuentes/verificación y tareas: SDD enlazado arriba. Criterios de aceptación sintéticos, con cobertura parcial en pruebas locales; T16 debe mapearlos individualmente:

| Test | Criterio medible / requisitos |
|---|---|
| BPP-AC-01 contrato KPI | Exactamente cuatro KPIs, tabla/nombres/grain/cadencia del briefing; consumo son eventos, no unidades; REQ 001–003 |
| BPP-AC-02 calidad | Rechazar coste ausente/NaN, moneda-country errónea, fecha naive/no primer día, clinic/department desconocido, batch/episode ausente, overflow; 0 particiones inválidas publicadas; REQ 004–007, 019 |
| BPP-AC-03 golden | Clínica sintética US: entradas 10.25+20.50=30.75 USD, 2 consumos de dos departamentos, 1 episodio duplicado y un lote repetido → counts 2/1/1; clínica UK 7.50 GBP nunca se suma; REQ 001–003, 008–010 |
| BPP-AC-04 duplicate | Duplicar una fila con mismo eventId/hash no cambia KPI; hash conflictivo bloquea publicación; REQ 008, 019 |
| BPP-AC-05 retry | Escenario 1.412/847: resultado final 1.412 claves, 0 duplicados, mismo output_hash que limpio; commit ambiguo confirmado vía run; REQ 010, 014 |
| BPP-AC-06 late/mutable | Tardío/mes movido/cambio coste/eliminación detectados en scan; ambos meses recalculados, periodo cerrado exige backfill; REQ 006, 011–012 |
| BPP-AC-07 zero/gap | Con movimiento real y cero eventos, status Incomplete y publicación anterior intacta; sólo cobertura completa permite cero; REQ 007, 013, 019 |
| BPP-AC-08 concurrent | Carrera scheduled/manual/backfill: un propietario, viejo fence rechazado, una publicación válida; REQ 015 |
| BPP-AC-09 resilience | Restart tras snapshot/transform/staging recupera checkpoints; cancelación no publica parcial; REQ 014–016 |
| BPP-AC-10 HTTP | 3 rutas normativas+poll, 202 durable/no espera, 401/403/409/422/503 correctos, default último mes completo; REQ 017–018, 020 |
| BPP-AC-11 security | Sin PHI real/simulado, sin usuario/paciente en salidas/logs, origen RO, no FX/cross-country leak, credenciales separadas; REQ 020–021 |
| BPP-AC-12 regression | Git sin cambios en código/frontend/migraciones/telemetría; si aparece reporte en base futura preservar handler/modelo y test; REQ 022–024 |

**Doce escenarios objetivo:** conservar aceptación exacta, no declararlos todos pendientes ni aprobados por contar 983 tests. Casos1.412/847, correcciones entre grupos y operación completa necesitan cierre; ejemplos sólo de suministros:

| # / situación | Riesgo | Esperado / prevención | Recuperación | Evidencia prevista |
|---|---|---|---|---|
| 1 mismo evento/recepción distinta | Doble gasto | eventId/hash único; recepción inexistente no decide | Dedup snapshot | AC04 |
| 2 carga parcial 847/1.412 | Pack parcial/duplicados | Staging aislado, UNIQUE, publicación atómica | Repetir upsert total | AC05 |
| 3 stockout tardío | KPI viejo incorrecto | Scan completo, mes event_time | Revised/parent_run o backfill | AC06 |
| 4 hora sin eventos con consumo real | Cero falso | Control volumen/cobertura | Incomplete, recuperar fuente | AC07 |
| 5 burst de entradas | Compra real vs backlog | Histograma event_time/observación, no inventar latencia | Reprocesar meses afectados | AC06/07 |
| 6 baja diaria brusca | Actividad baja vs pérdida | Comparar controles y baseline equivalente | Investigación, no extrapolar | AC07 |
| 7 DB cae tras transformación | Estado RAM perdido | OutputRef durable/hash | Retomar/recalcular snapshot | AC09 |
| 8 cliente offline | Mes equivocado | Preservar eventId/event_time | Scan y corrección/backfill | AC06 |
| 9 retry POST captura ambiguo | Filas dobles en origen | Capture actual no dedup, ETL dedup | Snapshot elimina contribución doble | AC04/05 |
| 10 dos corridas misma ventana | Overwrite viejo | UNIQUE lease/CAS/fence |409/espera; rechazar token viejo | AC08 |
| 11 dominio cambia retroactivamente | Clínica/coste/mes erróneo | Manifest contenido/catálogo, precedencia aprobada | Recalcular grupos viejos+nuevos | AC06 |
| 12 falta coste obligatorio | Gasto falsamente cero | Validación requerida por evento | Bloquear partición, implementar fuente aprobada | AC02 |

Validación ejecutada esta sesión: 159 pruebas existentes de `test_telemetry{,_context,_storage,_storage_mapping}.py`, **159 passed in 1.12 s**, sin skips. Python 3.12.11 del venv existente, desde `/private/tmp`, con lectura de env deshabilitada, DATABASE_URL vacío y RAG_ENABLED=false. Se deshabilitaron bytecode y cache. Estas pruebas usan dobles de persistencia; no verifican una integración PostgreSQL nueva. Se inspeccionó el JUnit histórico `docs/specs/telemetry-event-storage/revalidation-backend-tests-2026-12-15.xml`: 849 casos, sin failure/error/skipped. No se anuncia como nueva ejecución ni se instala dependencia o altera infraestructura para validar el diseño.

## 14. Security & Governance

Sólo suministros agregados por clínica/departamento; prohibida PHI real o simulada, identificadores de pacientes y diagnósticos en prompts, fixtures, tabla, API/logs. No joins de paciente. Conector origen SELECT read-only; writer reporting sólo en reporting y sin UPDATE/DELETE sobre telemetry_events; API reader SELECT de publicaciones/estado autorizados, sin credenciales worker. Secrets separados por entorno/región/finalidad y almacenados fuera del repositorio; sin tokens/URLs de conexión en errores. Los roles locales ya existen; esta reconciliación no aplica nuevos controles ni credenciales.

El briefing evita PHI, pero identificadores de eventos/suministros y acceso a auditoría no certifican anonimato ni cumplimiento. Revisión de Claire y Gobierno del Dato obligatoria para autorizar tratamiento real, retención o transferencias; no existe aprobación real nueva. No reutilizar aprobaciones históricas de inventario como permiso para este pipeline. Retención run/input/staging/publicación y disposición segura pendiente; 24 meses históricos de inventario no son política automática de reporting. Sin despliegue, datos reales o proveedor externo autorizados. HIPAA y UK GDPR separados; no fallback ni copia internacional de origen. El pack de suministros cross-country requiere comprobar base técnica/legal de acceso sin introducir datos sanitarios.

## 15. Risks, Dependencies & Open Decisions

| ID | Estado observado | Riesgo / pendiente |
|---|---|---|
| DEP01 | RESOLVED_SYNTHETIC | Cuatro eventos canónicos integrados; no alias legacy |
| DEP02 | RESOLVED_SYNTHETIC | Coste/clínica/departamento/lote actuales disponibles; históricosNULLno reconstruidos |
| DEP03 | PARTIAL | Outbox/scanner integrados y manifiesto local; falta cobertura operativa real |
| DEP04 | OPEN_REAL_USE | Claire/retención/credenciales operativas no aprobadas |
| DEP05 | RATIFIED_SYNTHETIC | D02/D03 cerradas para prototipo, no para operación real |
| DEP06 | PARTIAL | Prefect/packaging locales; Blocks/deployments pendientes |
| DEP07 | PARTIAL | Calendario 2027/proximidad sintéticos; fuera de 2027 bloqueado |
| DEP08 | OPEN | Scan materializado; bounds/paginación/benchmark operativos pendientes |
| DEP09 | DOCUMENTED | PostgreSQL autorizado, Supabase no integrado; aceptación académica de equivalencia pendiente |
| DEP10 | RESOLVED_COMMITTED | Reporte técnico/analysis integrados en main y rama; no modificarlos |
| DEP11 | PARTIAL | Diferencias detectadas; revisiones explícitas por hash ratificadas y ambos grupos implementados; sin anulación de fuente |
| DEP12 | OPEN_DOCUMENTATION | Briefing original sin seguimiento y enlace español ausente; conservarlo intacto |
| DEP13 | PARTIAL | Dos meses/retry/timeouts locales ratificados; SLA/observabilidad y escala pendientes |

No se usan aprobaciones de inventario como permiso real para reporting. El prototipo puede revisarse académicamente sin declararlo apto para clínica/producción; aceptación deParte2 y cierreGit siguen abiertos.

## 16. Future Implementation Roadmap

| Parte | Estado / siguiente paso |
|---|---|
| Parte 1 | Diseño original documentado; reconciliación local de16 secciones/24 REQ/18 tareas y revisión vigente |
| Parte 2 | Implementación sintética local parcial; cerrarT11/T13/T14/T16 y revisar candidatoT17 |
| Parte 3 | T18 PENDING: subflows/pack/dashboard tras aceptarParte2 |

Conservar cuatro KPI/tabla/monedas/RO sin PHI. No rehacer productores o reporte técnico. Antes de otra entrega mapearAC01–12, actualizar evidencia enfocada histórica, reconciliar contratos completos, preparar commit/candidato aislado y validar alcance. No introducir Cloud, datos reales,FX o infraestructura por esta hoja de ruta.

### Conformidad documental vigente

| Criterio | Evidencia / disposición |
|---|---|
| Empresa/audiencia/cadencia y cuatro KPI | §§1/3 y briefing; sin mezclar informes semanales |
| Fuente/destino/contratos | §§4/6/12; tabla exacta y paquete central local |
| DiagramaETL/decisiones | §5,D01–D09; ubicación real sin duplicados |
| Dedup/recovery/concurrencia | §§7–11; distinguir implementación y aceptación pendientes |
| Calidad/doce escenarios | §13 y tasksT16; no aceptar por conteo de tests |
| Seguridad/gobernanza | §14; prototipo sintético, review real pendiente |
| Estado/dependencias/roadmap | §§2/15/16; Git vs working tree y evidencias fechadas |
| SDD/trazabilidad |24 REQ y 18 tareas conservadas; reconciliation-review.md |

PASS de reconciliación documental no acreditaParte2 terminada, aprobación docente, implementación comprometida ni permiso clínico. No se modifican código, Rules, Memory Bank, briefing, dependencias o migraciones por actualizar este diseño.

## Incremento de retry y backfill — 2026-12-28

Pruebas1412/847sobre claves de entrada de staging, sin alterar el grain de salida. Backfill interno de meses con controles explícitos y checkpoints estables; cada mes tiene su transacción. Selección de grupos anterior/nuevo disponible; correcciones reales de fuentes/revisiones aún pendientes. Ver retry-backfill-plan.md y revisión del incremento en el expediente.

## Continuación ratificada — esquema y revisiones

Nueva0024normaliza el contrato a diez columnas y separa linaje, conservando el archivo físico original. Las notas previas de desviación describen0022antesde esa migración. Política explicit-source-hash-v1 ratificada en source-correction-authorization.md: ancla/hash/evidencia y proyección de los campos permitidos, sin escribir hechos originales. Ambas particiones se verifican/recalculan; sin correcciones no corroboradas,anulación oFX. Validación y límites en schema-revisions-delivery-review.md.

### Incremento local T14 — reserva y recuperación

El dispatcher renueva su lease cada 30 segundos con reloj PostgreSQL y CAS por
entorno/run/token/Running, sólo si no venció. Cada renovación tiene un timeout
de 10 segundos. Mantiene lease manual 120 segundos y Prefect local 600 segundos.
Si pierde la reserva cancela el trabajo cooperativo; otro token no se sobrescribe.
Cancelación consulta el marker, libera sólo el token propio vigente y retoma el
mismo UUID/checkpoint; sin marker al tercer intento queda Failed y libera ventana.
No se usa el resultado del executor como prueba de publicación. Sin nueva tabla,
campo HTTP, auditoría ni cambios de fuentes/KPI. Calendario ratificado sólo 2027.
Correlación con Prefect y observabilidad completa siguen pendientes en T14.

### T14 implementado localmente para el perfil sintético

Nueva0025 registra el UUID real de cada ejecución Prefect y añade heartbeat_at
a la solicitud, actualizado con reloj PostgreSQL en claim/renovación CAS. Conserva
ejecuciones previas y estados/tiempos/códigos cerrados, sin eventos/actores/tokens.
El operador local usa inspect_run con entorno/país para leer fases, conteos,
versiones/hashes, generación y liveness desde checkpoints verificados. Completed
requiere marker; metadata falsa queda Unconfirmed. Cancelación cierra sólo las
ejecuciones de la reserva vigente, preservando una publicación ya confirmada.
Downgrade poblado se rechaza; migraciones anteriores y fuentes intactas.

Suite final1.014 PASS/0skips con cinco casos nuevos y Prefect real. T14 implementado
localmente; T16/T17/Parte3 pendientes. Calendario ratificado sólo2027, sin Cloud,
SLA de producción ni aplicación de migraciones al entorno compartido. Ver la
revisión observability-delivery-review.md del expediente SDD.

### Cierre técnico local de Parte2

Suite final1.018 PASS/0skips, matriz AC01–12 y doce escenarios verificados. Caso
1412/847 en staging de entrada; grain de salida clínica-mes preservado. Restricción
documental deParte1 separada de la implementación aditiva autorizada deParte2.
Histogramas diarios/comparaciones de baseline son evidencia QA, sin detector
automático ni SLA de latencia. Roster sintético12 (9US/3UK) y polling cancelado
validado dentro del contrato actual. No borra ni reescribe fuentes.

Parte2 técnicamente cerrada en local; candidato y plan Git preparados sin
publicación. Parte3 preparada con tres subflows y contratos congelados, sin
implementación ni UI nueva. Evidencia y límites en part2-delivery-review.md del
expediente. Calendario2027, aceptación docente/gobernanza/producción separados.

### Parte3 validada en local

El coordinador usa extract_subflow/transform_subflow/load_subflow, cada uno con
una task existente y sólo UUID. Prefect registra jerarquía; PostgreSQL conserva
checkpoints y marker, que el padre exige tras el hijo de carga. Outputs/hash,
Decimal y contratos deParte2 congelados permanecen iguales. Fallo de carga
recupera snapshot/output; cancelación conserva metadata y evita publicación parcial.

prepare_board_pack usa el servicio mensual completo y devuelve Markdown con
cuatro KPI, tablas US/USD y UK/GBP separadas. Sin UI/ruta/dependencia/migración
nueva ni escritura de fuentes. Ejemplo sintético de dos fixtures; red12 verificada
por aceptación previa. Suite final1.028 PASS/0skips y diez casos nuevos. PR conjunta
Parte2/Parte3 al final; sin aprobación clínica/producción ni SLA real.

## Resilience audit increment — 2026-12-30

El usuario ratificó lotes distintos y autorizó caché persistente regional y
diagnósticos auxiliares para el prototipo sintético. La fórmula expiry_risk_count
permanece COUNT(DISTINCT lot_id) por clínica/mes. COUNT de flags canónicos equivale
sólo bajo una bandera por lote/clínica/mes, además de deduplicación; conflictos
siguen bloqueados. No se reescribe el briefing ni contratos de origen.

La task calculate_metrics_task reutiliza el cálculo puro con cache_key_fn y
cache_expiration de1hora. Identidad: instancia confiable, entorno/país/ventanaUTC,
hashes de entradas/manifiesto/catálogo/política y versiones de extracción/cálculo.
Key_storage y resultados JSON se guardan por entorno/país en BPP_CACHE_DIRECTORY,
fuera del homePrefect efímero; índice y resultados sobreviven a otros procesos.
Sólo agregados, sin eventos/DSN. Resultados corruptos/ausentes se regeneran.
Transform_task conserva validación y staging por cada run; carga/metadata no se
cachean. Un snapshot fresco y fencing siguen condicionando publicación.

Evaluation_snapshot_task opcional retorna un resumen agregado, invocada con
return_state=True e inspección explícita. Fallos secundarios conservan Completed
y se registran en reporting.pipeline_execution_diagnostics (nueva0026), fuera
de la transacción de negocio. El esquema mensual de10columnas y DTOpúblicos no
cambian. Los subflows/boardpackParte3 se mantienen. Metadata no escribible durante
una caída total dePG queda pendiente, nunca se anuncia guardada.

Entrada CLI desde raíz con entorno Python3.12 instalado:

```sh
python data/pipelines/pipeline.py --country US --month-start 2027-08-01
uv run --project services/central-api --frozen --no-sync python data/pipelines/pipeline.py --country US --month-start 2027-08-01
```

BPP_COUNTRY permite invocar sin flags y usa mesUTC anterior. Configuración local
privada, PGloopback, migraciones actuales y controles sintéticos de cobertura son
prerrequisitos. Código0 exige marker,1fallo crítico/Incomplete,2uso/config/período
inválido,130interrupción; no carga.envraíz ni duplicaETL. Calendario2027 continúa
limitando la ejecución por defecto en otros años; no se simula un año operativo.
Cadencia mensual y cron opt-in15 0 1 * *UTC se conservan. Dispatcher HTTPmanual
usará el mismo flow sin consumir solicitudes scheduled; API no calcula KPI.

Un adaptador en data limita SELECTs de origen por COUNT(limit+1) dentro del mismo
snapshotRR/RO antes de materializar, sin editar telemetría. BPP_MAX_SOURCE_ROWS
es un presupuesto técnico inicial100000/SELECT, configurable y sin truncamiento.
No SLAclínico, nuevo scheduler, Cloud, PHI ni migración de entorno compartido.
Evidencia vigente del incremento en docs/specs/business-performance-pipeline-part-02/.
## Authorized manual UTC month closure — 2026-12-30

La autorización posterior «hazlo» habilita el cambio interno de política de
source_closure para que la ejecución mensual manual no dependa del año de festivos
del scheduler. validate_run conserva mes cerrado y ventana de dos meses/backfill;
metrics conserva íntegramente las cuatro fórmulas y elimina sólo la guardia de año.
Extract y fresh-source check seleccionan utc-months-v1 fuera de2027; manifiesto e
identidad vinculan esa política. La ruta2027conserva parámetros/identidad previos.

El validador de telemetría mantiene reference2027-20261217por defecto; políticas
desconocidas, cobertura incompleta y meses abiertos siguen fallando. La ampliación
no modifica telemetry_events, eventos, análisis técnico, contratos HTTP, auth ni
calendarios. Scheduler y adaptadores avanzados de revisión/backfill por lotes
conservan su alcance2027. El comando raíz sin argumentos se prueba tanto en2027QA
como con el mes anterior del reloj real, seguido de SQL y HTTP de la misma publicación.

## Incremento Parte 3 — tasks KPI y dashboard mensual

Autorización posterior al SDD: el propietario indicó «adlante» tras la propuesta
concreta de diseño, proxy mensual limitado y PostgreSQL aislado. Se preserva esta
historia; el incremento no reconstruye los tres subflows ya integrados.

El padre transmite el conteo de extracción a transformación mediante keyword
opcional, valida el snapshot durable y transmite la referencia UUID de salida a
carga. Outputs existentes, marker, retries/cache/leases/cancelación se conservan.
Las cuatro fórmulas puras viven en metrics; wrappers de dominio distintos en
kpi_tasks se componen vía `.fn` dentro del cálculo cacheable, sin eventos en
metadata Prefect. La API directa y el hash mantienen equivalencia con main.

La nueva página Next `/next/reporting` lee el GET mensual existente. El proxy
habilita sólo esa lectura exacta; ningún endpoint de control adicional. Cuatro
KPI exactos, clínica/país/mes y USD/GBP separados, sin fórmulas JavaScript, nuevos
DTO o cambios en auth. La API conserva la lectura direction/compliance con ambos
ámbitos. La ausencia de publicación no se convierte en cero.

Unitarias raíz `tests/pipelines/test_pipeline.py`, regresión PostgreSQL y E2E con
12clínicas sintéticas se documentan en [PIPELINE_PRODUCTION_REPORT](PIPELINE_PRODUCTION_REPORT.md).
No nuevas dependencias, migraciones, fuentes o telemetría técnica modificadas;
no cumplimiento regulatorio, piloto, producción, commit/push/PR por inferencia.
