# Business Performance Data Pipeline — Parte 1 de 3

Fecha: 2026-12-16 (Europe/Madrid). Estado: **DESIGN_WITH_DEPENDENCIES**. Entrega exclusivamente documental; ninguna capacidad propuesta se presenta como implementada. Fuente normativa del hito: `healthcore-BRIEFING.md`, facilitado por el propietario durante esta sesión. Contexto empresarial y restricciones: `CONTEXT.md` y `AGENTS.md`. SDD: `docs/specs/business-performance-pipeline/{spec, plan, tasks}.md`.

## 1. Executive Summary

El **Monthly Clinic Supply Performance Report** permitirá a la Dra. Sandra Okonkwo y Claire comparar gasto en suministros, consumo, faltas de stock crítico y riesgo de caducidad entre clínicas. El resultado mensual tendrá una fila por clínica y país, con USD y GBP separados, disponible el primer día laborable del mes siguiente. Servirá para priorizar compras, investigar interrupciones y reducir riesgo de desperdicio; no contendrá información de pacientes.

Producirá exactamente **Supply Cost per Clinic**, **Supply Consumption Volume**, **Critical Stockout Frequency** y **Expiry Risk Count**. No producirá KPIs clínicos, financieros de pacientes ni RRHH. El código actual aporta infraestructura de telemetría y PostgreSQL, pero carece de los cuatro eventos y varios campos exigidos. El diseño es viable; la implementación requiere completar contratos y productores de suministros, aprobar controles y validar fuentes sintéticas. La cadencia mensual pertenece a este pack, no sustituye el informe ejecutivo semanal general de `CONTEXT.md`.

## 2. Current State / Estado Actual

### Baseline y evidencia

Rama inicial `main`, limpia; HEAD y `origin/main` = `6919c36661181a04c5cd7055b59877e6670f5106`. `git fetch origin` y `git pull --ff-only origin main` finalizaron correctamente; divergencia 0/0, pull `Already up to date`. Se creó `feature/business-performance-pipeline-design`. Las ramas `feature/telemetry-http-receipt` y `feature/telemetryEventStorage` tienen respectivamente 0/1 y 0/7 commits exclusivos frente a main: sus trabajos están integrados. No había rama previa de este hito. El propietario añadió después `healthcore-BRIEFING.md`, sin seguimiento; no es un archivo creado por el agente y no se modificará ni incluirá automáticamente en staging.

| Capacidad | Estado real | Evidencia relativa a raíz |
|---|---|---|
| API central FastAPI | Implementada | `services/central-api/app/main.py`; `services/central-api/README.md` |
| Captura HTTP | Implementada; contrato probado en esta sesión | `app/telemetry/router.py`: POST `/telemetry/events`, Bearer y `X-Telemetry-Context`; máximo 20 elementos/48 KiB |
| Validación | Implementada; probada | `app/telemetry/schemas.py`, `validation.py`: unión discriminada estricta, TypeAdapter, 2 KiB por evento, rechazo individual |
| Persistencia | Implementada; unit tests actuales y evidencia histórica PostgreSQL | `storage.py`, `repository.py`: un INSERT multirow y transacción propia por lote, ACK después de commit |
| Tabla | Modelo y migración implementados | `models.py`, `alembic/versions/0014_telemetry_events.py` |
| PostgreSQL | Configurado localmente, versión 16 en Compose | `docker-compose.yaml`, `app/db/session.py`; no se consultó DB en esta sesión |
| Supabase | Sin integración verificada | ADR-001 en `docs/specs/telemetry-event-storage/adrs.md` documenta sustitución anterior aprobada por PostgreSQL; no prueba aceptación de proveedor por evaluador |
| Identidad de evento | Implementada | `eventId` UUID del envelope, proyectado a `tags.eventId`; PK `id` de la fila es otra UUID |
| Deduplicación durable | Ausente | `repository.py` usa INSERT, sin UNIQUE por eventId ni ON CONFLICT |
| Tiempo | Sólo timestamp del evento | `mapping.py` convierte a UTC; no columna de recepción ni modificación |
| Reporte técnico pedido | No existe equivalente verificable | No `services/telemetry/analysis.py`, ni handler GET `/telemetry/report`; logs y sondas no equivalen a ese reporte |
| Prefect / reporting | No implementados | Sin dependencia Prefect en `pyproject.toml`/lock; sin módulo reporting ni tabla de destino en modelos/migraciones |
| Árbol data | Convenciones y pipeline RAG existente | raw: README; process/eval: artefactos RAG; pipelines: paquete knowledge. No pipeline de suministros |

`telemetry_events` tiene `id UUID PK DEFAULT gen_random_uuid()`, `timestamp TIMESTAMPTZ NOT NULL`, `service TEXT NOT NULL`, `event_type TEXT NOT NULL`, `level TEXT NOT NULL DEFAULT 'info'`, `value NUMERIC NULL`, `message TEXT NULL`, `tags JSONB NOT NULL DEFAULT '{}'`. CHECK level en info/warn/error; índices B-tree timestamp/event_type y GIN tags. No FK clínica, ingestion_time, updated_at ni restricción única de evento.

El catálogo 1.3.0 define 39 tipos: 12 de inventario (inbound/outbound completed, validación, escritura directa rechazada, umbrales activado/desactivado, vista/selección/inicio/abandono, ajuste y reconciliación); 5 de autenticación/sesión/autorización; 3 de navegación/timing/error; 6 de solicitud/caché/salud/alerta/notificación/job; integridad; 3 de incidencias; mutación Management; acceso de auditoría; 2 diagnósticos; y 5 agregados de citas/facturación/experiencia/RRHH/carga clínica. El catálogo completo está en `services/central-api/app/telemetry/event-contract.json`. Tener modelo no demuestra productor: alertas/notificaciones/jobs y los cinco agregados departamentales no tienen productor en el árbol inspeccionado. El cierre de captura documenta 31 tipos instrumentados parcialmente y 8 sin productor; no equivale a cobertura completa.

La proyección conserva jurisdiction/environment, eventId/schemaVersion y campos allowlisted por tipo, elimina userId/sessionId, permite requestId sólo en sinks internos. `service='backoffice'`, `level='info'`, `message=NULL`; `value` sólo contiene timing frontend. La cola interna es acotada y en memoria; no outbox durable ni entrega exactamente una vez. Inbound/outbound actuales llevan operationId/movementId/itemId; umbral lleva itemId/scopeId/episodeId. Ninguno conserva coste ni departamento ni un clinic_id directamente utilizable por el pack. scopeId es un seudónimo, no un clinic_id intercambiable.

### Dependencias y brecha

| Capacidad | Necesaria diseño | Necesaria implementación | Estado / evidencia |
|---|---|---|---|
| Captura y almacenamiento | Sí | Sí | Implementados, rutas anteriores |
| Cuatro eventos normativos | Sí, contratos propuestos | Sí | Ausentes; matriz §3 |
| eventId estable | Sí | Sí | Envelope disponible; estabilidad semántica de reemisiones requiere nuevo contrato |
| Tiempo de hecho y de recepción | Sí | Sí | event_time disponible; ingestion_time ausente; extracción completa compensatoria §4 |
| Coste, moneda, clínica, departamento, lote | Sí | Sí | Campos insuficientes en proyección existente |
| Actividad/completitud de fuente | Sí | Sí | Colas best effort; sin control de cierre de periodo |
| PostgreSQL | Sí | Sí | Configurado; ejecución real futura aislada obligatoria |
| Supabase literal | No, diseño PostgreSQL | Sólo si evaluador exige proveedor | Decisión académica pendiente; no introducir proveedor por inferencia |
| Prefect | Conceptual | Sí | No instalado; nueva dependencia requiere aprobación futura |
| Esquema reporting | Diseño | Sí | DDL propuesto, no aplicado |
| Tablas adicionales de negocio | Sólo control justificado | Según validación | inventory_movement/umbrales existen; coste/caducidad no disponibles; no join de paciente |

Ingeniería puede investigar fallos, latencia, rechazos y movimientos capturados; no puede contestar cuánto gastó cada clínica ni cuántos lotes están en riesgo. Contar filas brutas sobredimensiona actividad tras reintentos. Ninguno de los cuatro KPIs exactos es calculable de manera completa con el origen actual. **Gate: DESIGN_WITH_DEPENDENCIES**, no READY para implementar ni producir datos reales.

### Discrepancias y precedencia

1. El propietario identificó inicialmente company-BRIEFING con CONTEXT, después aportó el briefing específico. Este último fija alcance mensual de suministros; CONTEXT mantiene negocio y restricciones. No se trasladan los cinco KPIs ejecutivos generales a este hito.
2. Briefing exige `*_created`, `stock_threshold_triggered`, `supply_expiry_flagged`; código usa completed/activated y no tiene caducidad. No renombrar ni aliasar silenciosamente. D01 exige productor/contrato canónico futuro; una equivalencia necesita decisión explícita sobre semántica y coste.
3. Briefing dice añadir coste «ahora»; solicitud de esta entrega prohíbe código/contratos/migraciones. Se convierte en tarea futura pendiente, sin modificar telemetría.
4. Briefing consumo «por departamento», pero grain/DDL/endpoint son clínica-mes. D02 mantiene fila clínica-mes y reconcilia suma por departamento en transformación/linaje; no añade filas por departamento a la tabla normativa. Falta aprobación de valores y tratamiento de departamento desconocido.
5. Expiry describe lotes y fórmula cuenta eventos. D03 exige una bandera canónica por lote/clínica/mes y dedup semántica por esa clave; reiteraciones no crean nuevos lotes. Validar esta interpretación antes de implementar.
6. `services/reporting/` se exige como módulo nuevo; API real centralizada en services/central-api. D04 propone paquete importable `services/reporting` montado en la API existente; no segundo servicio ni traslado. Packaging/imports pendientes de validación.
7. README plantilla/technology-stack dicen ausencia de apps; current-state contiene rutas históricas backend/frontend. Código y restauración vigente demuestran services/central-api y uis/website. Se conservan las fuentes discrepantes; no se recrea frontend.
8. README de Memory Bank pide actualizar current-state; AGENTS y tarea excluyen memory-bank y rules. Se documenta aquí, sin modificarlos.
9. `healthcore-BRIEFING.md` referencia a sí mismo como briefing previo de telemetría y un enlace español ausente; el catálogo real sustituye esa evidencia faltante, no el requisito del hito. No se edita el documento empresarial.
10. El briefing denomina Claire Chief Compliance Officer; CONTEXT la identifica como responsable de Cumplimiento y Gobierno del Dato. Se usa nombre y función de CONTEXT, sin inventar cambio de cargo.

## 3. Business Purpose & KPI Contract

**Producir para la Dra. Sandra Okonkwo y Claire el Monthly Clinic Supply Performance Report, mensual y disponible el primer día laborable siguiente, con Supply Cost per Clinic, Supply Consumption Volume, Critical Stockout Frequency y Expiry Risk Count, alimentados exclusivamente por costes de inbound_order_created y recuentos de outbound_order_created, stock_threshold_triggered y supply_expiry_flagged.**

| KPI | Definición / fórmula | Unidad | Dimensiones / granularidad | Fuente / campos requeridos | Periodicidad / incompletitud |
|---|---|---|---|---|---|
| Supply Cost per Clinic | Gasto de compra mensual: SUM(total_cost) de entradas canónicas | USD US / GBP UK | clinic_id, country, mes UTC; sin FX | inbound_order_created: eventId, event_time, clinic_id, country, total_cost, currency | Mensual; coste ausente invalida partición, nunca se sustituye por cero |
| Supply Consumption Volume | Número de hechos de consumo, COUNT(eventId deduplicado), no unidades físicas | eventos | Clínica-mes; reconciliación interna por department | outbound_order_created: identidad/tiempo/clínica/país, department | Mensual; cobertura/departamento desconocido bloquea completitud |
| Critical Stockout Frequency | Número de cruces bajo mínimo, COUNT(eventId canónico) | episodios de cruce | Clínica-mes/país | stock_threshold_triggered: identidad/tiempo/clínica/país, episode_id, item_id | Mensual; una emisión por cruce; no cuenta cada sondeo bajo umbral |
| Expiry Risk Count | Número de lotes distintos marcados ese mes, COUNT(DISTINCT batch_id) por clínica, tras D03 | lotes | Clínica-mes/país | supply_expiry_flagged: identidad/tiempo/clínica/país, batch_id | Mensual; no inventar fecha ni umbral de proximidad; fuente debe definir flag |

Grain exacto: una fila por `(clinic_id, month_start)`; country es atributo validado y currency coincide, US/USD o UK/GBP. `month_start` primer día calendario UTC; ventana `[month_start 00:00Z, siguiente mes 00:00Z)`. No convertir ni sumar USD+GBP. Para todos los KPI cero sólo si hay cobertura positiva completa sin actividad; si faltan datos se conserva última publicación válida y se muestra estado incomplete/stale por metadatos del run, sin insertar ceros engañosos.

| KPI requerido | Evento normativo / equivalente observado | Disponibilidad | Brecha verificable |
|---|---|---|---|
| Coste | inbound_order_created / inbound_order_completed | Evento normativo ausente | Sin coste/moneda/clinic_id; no inferir gasto de delta o value |
| Consumo | outbound_order_created / outbound_order_completed | Equivalente no ratificado | Sin department/clinic_id; completed no demuestra created ni mismo hecho económico |
| Stockout | stock_threshold_triggered / inventory_threshold_activated | Transiciones persistentes, equivalencia pendiente | Falta clinic_id exportable; scopeId/episodeId HMAC no bastan para catálogo aprobado |
| Caducidad | supply_expiry_flagged / ninguno | Ausente | inventory_lot tiene código/artículo, sin fecha o flag de caducidad; productor inexistente |

## 4. Data Sources & Extraction Contract

Fuente KPI única: `telemetry_events`, sólo los cuatro event_type del briefing, con lectura de solo lectura. No usar otros eventos para construir KPIs v1. Contrato normalizado futuro, distinto del catálogo publicado actual:

| Campo | Tipo / significado |
|---|---|
| source_instance | TEXT, partición regional confiable asignada al conector, nunca derivada de jurisdiction=null |
| source_row_id / event_id | UUID de fila / UUID estable tags.eventId; se preserva en retries |
| event_time | TIMESTAMPTZ, timestamp original del hecho en UTC; no tiempo de flush |
| extraction_observed_at | TIMESTAMPTZ del snapshot; no equivale a ingestion_time histórico |
| event_type / schema_version | Tipo canónico y versión aprobada; no aceptar cambios desconocidos |
| clinic_id / country | TEXT de clínica de catálogo sintético aprobado y US/UK históricos del hecho |
| department | TEXT obligatorio para consumo; vocabulario de fuente pendiente |
| total_cost / currency | Decimal exacto / USD o GBP; obligatorio entrada; total de compra, no suma de precio unitario sin cantidad |
| episode_id / item_id / batch_id | Identificadores de suministros según tipo, sin persona/paciente |
| content_hash | SHA-256 de contenido canónico (incluido event_time), excluye PK de fila y extracción |

Propuesta de entrada: total_cost decimal como texto canónico en tags para evitar float JSON; transformarlo a Decimal, sin redondeo silencioso. Precision/escala máximas y política de devoluciones requieren validación de fuente. No cambiar hoy mapping ni event schema. Clínica debe ser identificable sin resolver seudónimos mediante claves de pacientes. No asumir que operationId/movementId son recuperables a UUID de dominio.

**D05 — extracción inicial completa con detección de diferencias**, ya que falta ingestion_time y CDC. En cada corrida tomar snapshot REPEATABLE READ READ ONLY, paginar por `(timestamp, id)` dentro de ese mismo snapshot, leer todos los cuatro tipos de la partición disponible y generar manifiesto de filas/eventos/hashes. Los límites de tiempo/volumen son fail-fast configurables; nunca truncar silenciosamente. No usar UUID aleatoria como watermark de ingesta ni MAX(timestamp) para descartar eventos tardíos.

Comparar con manifiesto persistido de última publicación: IDs nuevos, contenido cambiado o desapariciones marcan meses afectados, incluidos el mes viejo y nuevo si cambia timestamp/clinic_id. Recalcular desde origen completo las particiones afectadas dentro de ventana automática; diferencias fuera de ella producen alerta y backfill pendiente. Si no puede completarse el scan no avanza checkpoint ni certifica periodo. Snapshot y manifiesto deben persistirse antes de declarar Extraction Completed. Datos históricos ausentes por retención no se reconstruyen por inferencia.

Frecuencia propuesta: corrida mensual automática, manual y backfill explícitos; no polling de minutos para un pack mensual. Watermark persistente = identidad/hash del último snapshot completo y conjunto de meses publicados; no cursor de ingestion inexistente. Optimización incremental futura sólo cuando se apruebe un ingestion_time o mecanismo de cambios fiable; no presupone CDC. Índices existentes ayudan filtro/event_time; coste de scan y límite superior requieren prueba antes de implementación.

Sólo para controles, no nuevos KPIs: manifiesto de cierre emitido por la fuente con lista de clínicas, países, departamentos, volúmenes esperados y periodo/cobertura. No existe hoy. Puede reconciliar actividad de `inventory_movement` y transiciones de umbral mediante conector aprobado, pero no leer actor_id/reason ni tablas de paciente. Catálogo clinic_id-country y calendario son configuración versionada aprobada; no introducir join clínico ni tabla de negocio extra por defecto.

## 5. Pipeline Architecture

ETL: cálculo determinista Python/Decimal reutilizable, seguido de carga transaccional PostgreSQL; no se necesita warehouse, broker o servicio nuevo.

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
  D --> A[services/reporting: consulta autorizada]
  F[Prefect business_performance_flow] --> E
  F --> T
  F --> L
```

D01 contrato canónico futuro sin alias silencioso. D02 grain clínica-mes y detalle departamental sólo como reconciliación/linaje. D03 lote distinto por mes. D04 módulo reporting centralizado. D05 scan completo y manifest. D06 staging y publicación atómica. D07 exclusión durable/fencing. D08 dependencias puras para evolución subflows. D09 ventana de reapertura automática de dos meses propuesta (§7.4). Todas son decisiones propuestas, no autorizaciones de código, permisos, almacenamiento ni despliegue.

Extraction lee los cuatro tipos, valida snapshot y cobertura y selecciona meses afectados. Transformation en futuro `data/process/business_performance/` contiene funciones puras: normalización, dedup por evento, control de episodios/lotes, cálculo Decimal, agregación, reconciliación y resultados/error codes sin payload libre. Loading usa repositorio reporting, staging por run y transacción de publicación. Orquestación/adaptadores en futuro `data/pipelines/business_performance/`; ningún router contiene ETL. Artefactos de evaluación sintéticos en data/eval, sin sobrescribir raw. La ubicación de funciones en process es excepción documental explícita a la convención que reserva process principalmente a artefactos, requerida por este ejercicio; separar código de datasets en subdirectorios.

Descartados: reusar telemetry_events como destino (prohibido); renombrar completed a created automáticamente (semántica distinta); cálculo desde todos los 39 eventos (amplía scope); uso de source MAX(timestamp) incremental (pierde offline); suma de monedas o FX (fuera de v1); sólo BackgroundTasks/en memoria (no recuperable); microservicio FastAPI nuevo (arquitectura centralizada).

## 6. Destination Schema & Data Contracts

DDL **documental**, no ejecutado. Base exacta del briefing, con controles y metadatos propuestos añadidos:

```sql
CREATE SCHEMA IF NOT EXISTS reporting;
CREATE TABLE reporting.monthly_clinic_supply_performance (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  clinic_id text NOT NULL,
  country text NOT NULL CHECK (country IN ('US','UK')),
  month_start date NOT NULL CHECK (EXTRACT(DAY FROM month_start)=1),
  total_supply_cost numeric NOT NULL DEFAULT 0,
  supply_consumption_count integer NOT NULL DEFAULT 0 CHECK (supply_consumption_count>=0),
  critical_stockout_count integer NOT NULL DEFAULT 0 CHECK (critical_stockout_count>=0),
  expiry_risk_count integer NOT NULL DEFAULT 0 CHECK (expiry_risk_count>=0),
  currency text NOT NULL,
  computed_at timestamptz NOT NULL DEFAULT now(),
  run_id uuid NOT NULL,
  calculation_version text NOT NULL,
  source_manifest_hash text NOT NULL,
  UNIQUE (clinic_id,month_start),
  CHECK ((country='US' AND currency='USD') OR (country='UK' AND currency='GBP'))
);
CREATE INDEX ix_mcsp_month_country
  ON reporting.monthly_clinic_supply_performance(month_start,country);
```

Mantener id en conflicto; actualizar todos los KPI, country/currency validados y linaje mediante `ON CONFLICT (clinic_id, month_start) DO UPDATE`. No usar incrementos acumulativos. country nunca añade segunda fila a la misma clínica-mes; desacuerdo exige validación. No imponer CHECK coste>=0 hasta decidir devoluciones. INTEGER counts requiere rechazar overflow, no wrap. NUMERIC sin escala normativa conserva exactitud. No particionado físico inicial; partición lógica clínica-mes y país/instancia regional para ejecución. FK run_id a pipeline_runs se incorporaría en futura migración después de crear auxiliar.

Auxiliares propuestas, todas en reporting y mínimas para recuperación: `pipeline_runs` (§8), `pipeline_run_inputs` (run_id/source_instance/source_row_id/event_id/hash/event_time/mes; PK run_id, source_instance, source_row_id), `pipeline_run_outputs` (staging run_id, clinic_id, month_start y columnas KPI; PK misma clave) y `pipeline_window_locks` (§10). Guardan identificadores de suministros/metadatos, jamás PHI. Snapshot normalizado persistido sólo con campos aprobados permite retomar transformación; no volcar tags arbitrarios. Conservar revisiones previas en historial de publicación por run, utilizando staging final inmutable; evita una segunda tabla de KPIs redundante. Permisos/retención de estos identificadores requieren revisión.

## 7. Idempotency & Deduplication

### 7.1 Source deduplication

Clave `(source_instance, eventId)`; source_instance regional confiable, no jurisdicción null del payload. Mismo hash canónico = una sola contribución, aunque dos filas tengan distintas PK/observed_at. Hash distinto con mismo eventId = conflicto permanente, no elegir por PK o recepción; bloquear partición y pedir revisión/versionado autorizado. Reemisiones del mismo hecho deben conservar eventId. Nuevas UUID para la misma operación requieren unicidad semántica fuente: entrada/consumo por operation_id, stockout por episode_id y caducidad por batch_id/clínica/mes. Este contrato aún no está en origen, por lo que la implementación depende de aprobarlo.

### 7.2 Deterministic aggregation

Clave de salida `(clinic_id, month_start)`; country/moneda de catálogo histórico. Orden estable event_time, eventId; Decimal exacto para coste. Conteos sobre hechos únicos; consumo por departamento debe reconciliar al total de clínica. Stockout cuenta una activación del episodio, caducidad un lote por mes. No generar combinaciones artificiales ni filas para departamentos. Mismo snapshot/versión/configuración = mismos KPI/hash, aun si run_id y computed_at difieren.

### 7.3 Idempotent loading

Staging por run puede cargarse en chunks; no es publicación. Con **1.412 registros calculados, 847 staged y timeout**, comprobar staging persistente y hash, upsert los 1.412 por su PK de staging, completar/reconciliar manifiesto y publicar. Se obtienen 1.412, nunca 2.259. Si timeout ocurrió en COMMIT final, consultar run.status/publication_generation y hash: si Completed, devolver resultado existente; si no hay commit, repetir publicación completa. No confirmar éxito por filas parciales.

D06: transacción única de publicación para conjunto completo solicitado: verificar lock/fence, cobertura, version/hash, upsert reemplazando valores, reconciliar claves esperadas y marcar run Completed/checkpoint/publication_generation en el mismo commit. Cancelación/caída revierte transacción. Diferencias que eliminan grupos no se resuelven con sólo upsert: una clínica activa cubierta sin actividad produce fila cero; retiro/cambio de clínica o desaparición de datos requiere disposición explícita y tombstone/revisión histórica, sin borrado automático de reporting. El ejemplo 1.412 corresponde a backfill, no al tamaño mensual ordinario de 12 clínicas.

### 7.4 Late-arriving events

Propuesta operativa D09: reabrir automáticamente los dos meses calendario cerrados más recientes cuando el manifiesto detecta diferencias, manteniendo estado revised y linaje a corrida sustituida. Periodos más antiguos quedan cerrados para automatismo: alerta y backfill manual autorizado, nunca ignorar definitivamente. Plazo de dos meses es decisión técnica revisable, no requisito del briefing ni garantía de llegada máxima. La corrida vieja no puede sobrescribir generación nueva (§10). Cada publicación revisionada conserva input hash, versión, fecha y parent_run_id. Eventos offline pertenecen a event_time, no mes de flush.

### 7.5 Mutable sources

API de telemetría es append-only, pero propietario SQL puede alterar contenido y no existe updated_at. D05 compara snapshots completos: hash modificado, ID eliminado o evento movido de mes/clínica recalcula particiones vieja y nueva. Mismo eventId con variantes simultáneas es conflicto; corrección aprobada debe tener revisión/precedencia explícita, no last-write-wins ambiguo. Si cambia registro de dominio usado sólo para control, comparar su versión/hash/catálogo histórico también. No prometer captura incremental de mutaciones ni CDC. Retención insuficiente bloquea backfill y obliga a recuperar un snapshot aprobado.

## 8. Observability & Audit Trail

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

D07: identidad de corrida independiente de ventana; exclusión por `(source_instance, country, month_start)`, todas las clínicas del país, adquirida atómicamente en `reporting.pipeline_window_locks` con UNIQUE/PK de esa clave. Lease con owner_run_id, expires_at y fencing_token monotónico. Adquirir/renovar con transacción y compare-and-swap; nunca check previo seguido de INSERT sin protección. Backfill adquiere todos los meses en orden ascendente; si falla uno no publica conjunto parcial.

Programada/manual/retry/backfill con ventana solapada: misma request_key y parámetros = corrida existente; clave reutilizada con parámetros distintos =409. Otra corrida solapada =409 o espera programada acotada, no ETL paralelo de la misma ventana. No colisión entre US y UK en instancias legalmente separadas. Cada publicación bloquea fila de lock FOR UPDATE, comprueba propietario/fence y obtiene generación mayor; worker antiguo no puede escribir tras lease recuperado. Recalcular dentro de lock a partir de snapshot fresco; staging previo sólo se reusa si hash y generación base siguen vigentes.

Liberación por propietario tras commit/rollback; proceso muerto → expiración y recuperación transaccional con token aumentado. Si worker viejo reanuda pierde CAS y aborta. Heartbeat no modifica las tablas negocio. Prefect concurrency limit sirve como optimización, no sustituye guard DB. Lecturas fijan una publicación por país/mes en snapshot; endpoint devuelve todos los países sólo cuando ambos tienen generación mensual completa (o503 con estado incomplete), sin presentar un pack global parcial. No transferencia sanitaria internacional: agregados de suministros requieren igualmente aprobación de arquitectura y acceso; jurisdicciones no se mezclan por defecto.

## 11. Prefect Orchestration Design

Contrato futuro `business_performance_flow(month_start, month_end, source_instance, country, mode, run_id, calculation_version)` → `RunResult(run_id, status, output_hash, generation)`. Meses ISO primer día, end exclusivo; mode scheduled/manual/backfill. El flow valida configuración, reclama ventanas, delega tasks, renueva lease, publica y finaliza. Prefect flow_run_id se guarda como correlación; no sustituye run_id emitido por reporting.

| Task | Entrada → salida | Responsabilidad / dependencia | Retries / timeout propuesto |
|---|---|---|---|
| extract_business_events | RunContext → SnapshotRef | Scan read-only, validación/manifest/cobertura; después del lock | Transitorios 3 total; 10 min configurable |
| transform_business_metrics | SnapshotRef + versión → OutputRef | Funciones puras process, validación/dedup/KPI; después extracción durable | Sin retry validación; 5 min |
| load_business_metrics | OutputRef + fence → PublicationRef | Staging/reconciliación/upsert+run+watermark; después transformación | Transitorios 3 total; 5 min; COMMIT ambiguo se verifica |

Estados Prefect Running, Completed y Failed; Cancelled mapeado explícitamente; un flow sin cobertura termina Failed, run persistente Incomplete. Prefect Completed sólo después de publicación durable; timeout/exception jamás completan por contador staged. Callbacks sanitizados sincronizan estado sin depender sólo de hooks de Prefect. Crash entre solicitud y deployment: dispatcher recupera Pending; run_id único evita duplicar publicación.

Deployment propuesto por instancia regional: monthly-clinic-supply-performance-us/uk, sin instalar ahora. Schedule técnico inicial primer día calendario a 00:15 UTC; procesa el mes anterior, de modo que puede estar listo antes del primer día laborable. Calendario de festivos/hora máxima y cobertura de cierre se validan con negocio; si fuente no cerrada reintento programado supervisado, con alarma de incumplimiento del primer día laborable, nunca Completed incompleto. No afirmar que existan deployments/work pools/server/Cloud. Manual vía submission durable asincrónica; backfill con rango/permiso específico.

Blocks propuestos: conexiones PostgreSQL regionales con identidades separadas lectura y reporting; Secret para credenciales, fuera de código/logs; configuración versionada de catálogo/calendario/límites/ventana de corrección. Secrets no en parámetros públicos, Prefect UI ni snapshot. Decisión sobre ejecución local de Prefect vs Cloud requiere revisión de datos/infraestructura antes de proveedor externo. D08 preserva SnapshotRef/OutputRef/RunContext en subflows Parte 3; no cambiar funciones puras al dividir flow.

## 12. Application Integration — Design Only

Futuro paquete `services/reporting/` (schemas/router/service/repository), registrado en FastAPI central existente mediante packaging explícito a validar. Imports conceptuales: router → reporting service; service → `data/pipelines/business_performance` submission/status; pipeline → funciones de `data/process/business_performance`; lectura → repositorio reporting de conexión autorizada. No sys.path hacks ni servidor segundo. GET no dispara flow; POST no espera ETL. Estas rutas no existen actualmente.

Autenticación Bearer existente; nuevas capacidades **propuestas**, no concedidas hoy: reporting:read para Dirección y Claire en alcance aprobado; reporting:run para Tecnología/admin autorizado; reporting:backfill adicional. El JWT actual no acredita scope regional individual completo: autorización de alcance requiere diseño/revisión futura, sin desactivar políticas existentes.

| Endpoint | Request / parámetros | Response / códigos / delegación |
|---|---|---|
| GET `/reporting/monthly-clinic-supply-performance` | Sin body; month_start opcional YYYY-MM-01, defaults mes más reciente completo para ambos países; filtros adicionales fuera de v1 | 200 `{month_start, clinics:[{clinic_id, country, total_supply_cost, supply_consumption_count, critical_stockout_count, expiry_risk_count, currency}]}` exacto del briefing; repositorio lectura, no ETL. 401/403, 422 fecha, 404 sin mes publicado, 503 pack incompleto/fuente de lectura caída |
| GET `/reporting/pipeline-runs/latest` | Sin body; consulta run más reciente visible; country opcional validado | 200 `{run_id, status, started_at, finished_at, window_start, window_end, records_processed, records_loaded, calculation_version, error_code}`; reporting status/repository. 401/403, 404 ninguno, 422 filtro, 503 DB |
| POST `/reporting/pipeline-runs` | Header Idempotency-Key; body `{month_start, month_end?, country, mode}`; month_end exclusivo default siguiente mes; manual/default; backfill permiso adicional; límites rango/config | 202 `{run_id, status:'Pending', status_url:'/reporting/pipeline-runs/{run_id}'}`, Location; service registra solicitud durable y delega dispatcher/deployment. 401/403, 409 clave distinta o lock solapado, 422 fecha/rango, 503 no puede persistir solicitud |
| GET `/reporting/pipeline-runs/{run_id}` | UUID en ruta, sin body | 200 mismo contrato de estado; 404 inexistente/no visible, 401/403, 422 UUID, 503 DB; permite polling de202 |

Coste JSON numérico según ejemplo, serialización Decimal sin float intermediario; el roundtrip exacto deberá probarse en Parte 2. computed_at y metadatos de corrida serían consultables por estado/headers, sin alterar el body normativo. Cache-Control no-store y errores sanitizados sin datos de paciente ni SQL. Defaults no eligen el último run fallido como mes de negocio; campos desconocidos se rechazan. US/UK se muestran por separado, sin total monetario combinado. No cambios en captura ni handlers existentes; ausencia de reporte técnico documentada.

## 13. Data Quality & Acceptance Criteria

Requisitos EARS completos/prioridades/fuentes/verificación y tareas: SDD enlazado arriba. Acceptance tests futuros sintéticos:

| Test | Criterio medible / requisitos |
|---|---|
| BPP-AC-01 contrato KPI | Exactamente cuatro KPIs, tabla/nombres/grain/cadencia del briefing; consumo son eventos, no unidades; REQ001–003 |
| BPP-AC-02 calidad | Rechazar coste ausente/NaN, moneda-country errónea, fecha naive/no primer día, clinic/department desconocido, batch/episode ausente, overflow; 0 particiones inválidas publicadas; REQ004–007, 019 |
| BPP-AC-03 golden | Clínica sintética US: entradas 10.25+20.50=30.75 USD, 2 consumos de dos departamentos, 1 episodio duplicado y un lote repetido → counts 2/1/1; clínica UK 7.50 GBP nunca se suma; REQ001–003, 008–010 |
| BPP-AC-04 duplicate | Duplicar una fila con mismo eventId/hash no cambia KPI; hash conflictivo bloquea publicación; REQ008, 019 |
| BPP-AC-05 retry | Escenario 1.412/847: resultado final 1.412 claves, 0 duplicados, mismo output_hash que limpio; commit ambiguo confirmado vía run; REQ010, 014 |
| BPP-AC-06 late/mutable | Tardío/mes movido/cambio coste/eliminación detectados en scan; ambos meses recalculados, periodo cerrado exige backfill; REQ006, 011–012 |
| BPP-AC-07 zero/gap | Con movimiento real y cero eventos, status Incomplete y publicación anterior intacta; sólo cobertura completa permite cero; REQ007, 013, 019 |
| BPP-AC-08 concurrent | Carrera scheduled/manual/backfill: un propietario, viejo fence rechazado, una publicación válida; REQ015 |
| BPP-AC-09 resilience | Restart tras snapshot/transform/staging recupera checkpoints; cancelación no publica parcial; REQ014–016 |
| BPP-AC-10 HTTP | 3 rutas normativas+poll, 202 durable/no espera, 401/403/409/422/503 correctos, default último mes completo; REQ017–018, 020 |
| BPP-AC-11 security | Sin PHI real/simulado, sin usuario/paciente en salidas/logs, origen RO, no FX/cross-country leak, credenciales separadas; REQ020–021 |
| BPP-AC-12 regression | Git sin cambios en código/frontend/migraciones/telemetría; si aparece reporte en base futura preservar handler/modelo y test; REQ022–024 |

**Escenarios obligatorios**, todos mecanismos propuestos y tests pendientes; ejemplos sólo de suministros:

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

Validación ejecutada esta sesión: 159 pruebas existentes de `test_telemetry{,_context,_storage,_storage_mapping}.py`, **159 passed in 1.12s**, sin skips. Python 3.12.11 del venv existente, desde `/private/tmp`, con lectura de env deshabilitada, DATABASE_URL vacío y RAG_ENABLED=false. Se deshabilitaron bytecode y cache. Estas pruebas usan dobles de persistencia; no verifican una integración PostgreSQL nueva. Se inspeccionó el JUnit histórico `docs/specs/telemetry-event-storage/revalidation-backend-tests-2026-12-15.xml`: 849 casos, sin failure/error/skipped. No se anuncia como nueva ejecución ni se instala dependencia o altera infraestructura para validar el diseño.

## 14. Security & Governance

Sólo suministros agregados por clínica/departamento; prohibida PHI real o simulada, identificadores de pacientes y diagnósticos en prompts, fixtures, tabla, API/logs. No joins de paciente. Conector origen SELECT read-only; writer reporting sólo en reporting y sin UPDATE/DELETE sobre telemetry_events; API reader SELECT de publicaciones/estado autorizados, sin credenciales worker. Secrets separados por entorno/región/finalidad y almacenados fuera del repositorio; sin tokens/URLs de conexión en errores. Config/roles nuevos no se aplican en esta entrega.

El briefing evita PHI, pero identificadores de eventos/suministros y acceso a auditoría no certifican anonimato ni cumplimiento. Revisión de Claire y Gobierno del Dato obligatoria antes de implementar tratamiento/auditoría/retención o transferencias; no existe aprobación real nueva. No reutilizar aprobaciones históricas de inventario como permiso para este pipeline. Retención run/input/staging/publicación y disposición segura pendiente; 24 meses históricos de inventario no son política automática de reporting. Sin despliegue, datos reales o proveedor externo autorizados. HIPAA y UK GDPR separados; no fallback ni copia internacional de origen. El pack de suministros cross-country requiere comprobar base técnica/legal de acceso sin introducir datos sanitarios.

## 15. Risks, Dependencies & Open Decisions

| ID / prioridad | Tipo / riesgo | Impacto | Mitigación / decisión / evidencia |
|---|---|---|---|
| DEP01 P0 | Implementación: cuatro eventos inexistentes | Ningún KPI completos | Contratos/productores canónicos, aprobar semántica created/completed; mapping/productores actuales |
| DEP02 P0 | Implementación:coste/clinic/department/batch ausentes | Grain/gasto/caducidad inviables | Ampliación explícita futura con fuente, moneda; models/event-contract |
| DEP03 P0 | Implementación:cobertura best effort | Ceros falsos | Manifiesto cierre/reconciliación fuente; ServerQueue |
| DEP04 P0 | Implementación:Cumplimiento/permisos/retención | No activar tratamiento real | Revisión Claire; CONTEXT/AGENTS |
| DEP05 P1 | Decisión:D02/D03 | Ambigüedad departamento/lotes | Ratificar clínica-mes y distinct batch, sin cambiar granularidad; briefing§2/4/5 |
| DEP06 P1 | Implementación:Prefect/packaging/Blocks ausentes | No flow executable | Aprobar dependencia/infra y probar imports centrales; pyproject |
| DEP07 P1 | Decisión calendario/hora límite/proximidad caducidad | SLA/fuente incompletos | Negocio valida calendarios US/UK, cierre y flag; no inventar umbral; briefing§1/2 |
| DEP08 P1 | Scan completo sin ingestion/CDC | Coste escala/retención | Benchmark/caps fail-fast; optimización futura sólo con cambios fiables; models |
| DEP09 P1 | Supabase literal vs PG actual | Evaluación proveedor | Confirmar aceptación sustitución anterior, no afirmar Supabase probado; ADR001 |
| DEP10 P1 | Reporte técnico esperado ausente | Requisito de compatibilidad mal descrito | Preservar árbol real y registrar ausencia, no implementarlo; rg/openAPI |
| DEP11 P1 | Mutación/eliminación SQL sin updated_at | Revisiones ambiguas | Snapshots/corrección versionada; conflictos fallan; models/repository |
| DEP12 P1 | Briefing nuevo sin seguimiento/enlace español ausente | Fuente no disponible al clonar | Propietario debe versionar fuente o autorizar inclusión separada; no editarla |
| DEP13 P1 | D09 dos meses/retries/timeouts propuestos | Parámetros no medidos | Validar en Parte 2; no requisitos corporativos inventados |

No hay bloqueo normativo esencial tras aportar el briefing: tabla, KPI, audiencia, cadencia y grain exactos identificados. Estas brechas bloquean implementación o cierre de decisiones, no el diseño completo. Entrega Parte 1 puede validarse sin afirmar que esas dependencias están resueltas.

## 16. Future Implementation Roadmap

Parte 1: expediente autocontenido, SDD/decisiones/tests previstos, validación documental y regression guard. Parte 2: gate fuente/semántica/gobernanza → contratos/productores aprobados → fuentes sintéticas completas → packaging/Prefect aprobado → migraciones reporting nuevas autorizadas → extracción/transformación/carga → pruebas PG aisladas, errores/concurrencia/API → revisión validate-delivery. Parte 3: subflows reutilizando referencias, dashboard/pack, observabilidad avanzada, operación/backfill y escalabilidad medidos; sin FX ni KPIs extra por defecto. Todas las tareas de implementación pendientes; plan no autoriza ejecutarlas.

### Matriz de conformidad Parte 1

| Requisito 4Geeks | Evidencia | Resultado documental |
|---|---|---|
| Markdown autocontenido/16 secciones | Este archivo | PASS |
| Contexto/Git/aislamiento/auditoría | §2; contexto leído, fetch/pull/branch | PASS |
| Briefing correcto/empresa/audiencia/entregable/cadencia | §1/3; healthcore-BRIEFING§1 | PASS |
| Exactamente cuatro KPIs/métricas/fórmulas/grain | §3; briefing§2–4, D02/D03 explícitas | PASS con decisiones pendientes |
| Fuentes reales/modelos/timestamps/mutables | §2/4/7.5 | PASS |
| ETL/Mermaid/responsabilidades/ubicaciones | §5 | PASS |
| Tabla exacta/schema reporting/DDL/upsert | §6; briefing§5 | PASS |
| Dedup/determinismo/retry1412/847/tardíos | §7 | PASS |
| Observabilidad/run fields/heartbeat/cero vs gap | §8 | PASS |
| Recuperabilidad/checkpoints/COMMIT ambiguo | §9 | PASS |
| Concurrencia/fencing/locks | §10 | PASS |
| Prefect: un flow/3 tasks/estados/retries/deployment/Blocks | §11 | PASS conceptual |
| Reporting: tres endpoints/imports/asíncrono/auth | §12 | PASS diseño |
| Calidad/12 escenarios/EARS/tareas/trazabilidad | §13; SDD spec/tasks | PASS diseño |
| Seguridad/gobernanza/sin PHI/sin FX | §14 | PASS diseño; review implementación pendiente |
| Riesgos/dependencias/roadmap | §15/16; SDD plan | PASS |
| Reporte técnico/conservación de handlers/contratos | §2/12; Git baseline sin cambios funcionales | PASS preservación; reporte ausente |
| Sin flows/endpoints/tablas/migraciones/frontend instalados | Git sólo documentos | PASS |
| Tests existentes relevantes | §13, 159 passed unidad; sin DB | PASS alcance documental |
| Revisión final/diff/enlaces/consistencia | docs/specs/business-performance-pipeline/delivery-review.md | PASS documental |
| Staging/commit/publicación condicional | Sólo tras PASS de revisión; cinco documentos propios y briefing separado | Preparado; resultado Git en informe final de sesión |

PASS diseño no significa IMPLEMENTED, integración real nueva, aprobación regulatoria ni permiso de piloto/producción. El expediente de entrega registrará comandos observados y estado final sin convertir pendientes en éxitos.
