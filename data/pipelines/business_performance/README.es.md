# Pipeline de rendimiento mensual

La única implementación ETL vive en `src/healthcore_business_performance/`:
extracción, cálculo determinista, transformación, publicación atómica, revisiones,
backfill, reservas del worker, diagnóstico y flows/subflows de Prefect.
La API FastAPI central conserva HTTP, permisos, DTO, modelos SQLAlchemy
compartidos y contratos de origen. Es un paquete del mismo runtime, no otro servicio.

## Soporte vigente de meses UTC manuales

El cierre autorizado admite ejecuciones CLI/API mensuales manuales para meses UTC
cerrados de otros años, conservando cobertura, aislamiento regional y calidad de
fuente. `BPP_COUNTRY=US python data/pipelines/pipeline.py` selecciona el mes UTC
anterior real. La configuración es explícita; el comando no carga.env. Los meses
anteriores a la ventana manual de dos meses siguen requiriendo backfill. Sin
cobertura confiable no se produce una publicación válida.

El validador compartido conserva2027por defecto. El pipeline selecciona
`utc-months-v1` para otros años tanto al extraer como al comprobar la fuente fresca
antes de publicar; la política participa en la identidad del snapshot. La ruta2027
permanece estable. El scheduler de festivos y los adaptadores avanzados de revisión
y lotes conservan su alcance previo; el agregado manual no infiere calendarios.
Las afirmaciones posteriores de ejecución manual sólo2027son historia. Evidencias
en la revisión de cierre de `docs/specs/business-performance-pipeline-part-02/`.

## Instalación y ejecución

Hatch `force-include` incorpora el paquete a la rueda de la API. No se introduce
una dependencia externa ni otro entorno. La instalación editable incluye una
copia del paquete externo: tras cambiar su código, actualizar con
`uv sync --frozen --reinstall-package healthcore-central-api`. Desde `services/central-api`, tras
`uv sync --frozen`:

```sh
uv run --frozen reporting-orchestrate --plan --at 2027-05-01T00:15:00+00:00
uv run --frozen reporting-orchestrate --country US --once
```

El CLI usa `healthcore_business_performance.local_runner:main`. Requiere
PostgreSQL local development/test aprobado, migraciones vigentes, catálogos
regionales y controles sintéticos confiables. Sin cobertura queda Incomplete.
Sólo2027; sin datos de pacientes, deployment compartido ni uso clínico/producción.

## Delegación HTTP

`app.reporting.service` delega en `healthcore_business_performance.requests`:

| Endpoint | Función del pipeline |
|---|---|
| GET `/reporting/monthly-clinic-supply-performance` | `monthly_pack`: lectura consistente de publicaciones, sin ETL durante la petición |
| GET `/reporting/pipeline-runs/latest` y GET `/reporting/pipeline-runs/{run_id}` | `run_status`: consulta de corrida/publicación durable |
| POST `/reporting/pipeline-runs` | `submit`: registro durable y202; después `jobs.process_once` despacha el ETL |

El worker Prefect ejecuta `orchestration.business_performance_flow` con
`extract_subflow`, `transform_subflow` y `load_subflow`. Los adaptadores de datos
reciben la session factory explícita; el runner local utiliza la configuración
existente de la aplicación. Los imports de modelos/contratos compartidos no
trasladan el ETL a services. `PipelineRequestError` se convierte a HTTP sólo en
el adaptador FastAPI. Reporte/análisis y contratos de fuente conservados;
sólo cambia el import interno de revisiones.

Validación y alcance: `docs/specs/business-performance-pipeline/etl-relocation-review.md`.
[English](README.md).

## CLI desde la raíz — incremento inicial (histórico)

El paquete instalado ofrece ahora un comando finito desde la raíz del monorepo:

```sh
python data/pipelines/pipeline.py --country US --month-start 2027-08-01
uv run --project services/central-api --frozen python data/pipelines/pipeline.py --country US --month-start 2027-08-01
```

Utiliza el entorno Python3.12 configurado y actualiza la instalación existente
de la API central después de cambiar este paquete externo. El script no añade
sys.path, otro ETL ni scheduler. Exige país US/UK explícito y usa por defecto el
mes anterior UTC. Sin país o runtime local/privado válido sale2; años no soportados
y meses sin cerrar también salen2. Sólo2027 está soportado. El proceso lee las
variables de entorno, sin cargar implícitamente el.env de la raíz. Se conservan
los guards de development/test, PostgreSQLloopback y Prefectlocal privado; las
URL/claves de Cloud se rechazan y no se sustituyen.

El dispatcher persiste/reserva la misma solicitud que la API y ejecuta el flow
Prefect existente. Código0 exige marker durable; Failed/Incomplete/error crítico
dan1, interrupción130. La espera se limita a30minutos como límite local de
recuperación, no SLAempresarial. La clave CLIpor defecto recupera la misma corrida;
--idempotency-key con una clave nueva permite otra corrida tras estado terminal.
--run-id recupera un UUID conocido del mismo país/ventana y no se combina con
--idempotency-key. No se añaden permisos HTTP.

El clasificador reconoce timeout/desconexión y códigos PostgreSQL de conexión,
serialización y deadlock, incluso dentro de errores saneados. Configuración y
RuntimeError arbitrario no consumen reintentos de taskPrefect. Se conservan2retries
y esperas1/5s; el dispatcher mantiene su límite separado de3intentos. Evaluación
opcional, caché persistida y diagnósticos estaban pendientes en este incremento
inicial; su implementación autorizada figura en la sección vigente siguiente.

## Caché persistente de cálculo y diagnósticos secundarios

El incremento de resiliencia está autorizado para el prototipo sintético. Expiry
Risk Count conserva lotes distintos por clínica/mes; contar flags canónicos es
equivalente bajo un flag por lote/clínica/mes tras deduplicar identidades. Los
nombres de KPI y contratos de Parte3 se conservan.

`calculate_metrics_task` persiste sólo el agregado como JSON, con cache_key_fn y
expiración de una hora. La clave incluye instancia confiable, entorno/país, ventana
UTC, hashes de entradas/manifiesto/catálogo/política y versiones de extracción y
cálculo. Contenido nuevo invalida la clave inmediatamente. El índice de claves
Prefect y los resultados viven en
`BPP_CACHE_DIRECTORY/<entorno>/<país>/{keys,results}`. La base debe ser absoluta;
por defecto es `~/.cache/healthcore-business-performance`. Ambos sobreviven a homes
Prefect efímeros, sin servidor compartido ni Cloud. Sólo se guardan agregados en
directorios privados. Resultados corruptos o ausentes se regeneran desde checkpoints
verificados; validación, staging, carga y metadata siempre se ejecutan.

La task no crítica `evaluation_snapshot_task` genera un resumen agregado de la
publicación mediante return_state=True e inspección explícita. Su fallo conserva
Completed y código CLI0. La migración0026 añade sólo
`reporting.pipeline_execution_diagnostics`: resultados por ejecución/task, errores
seguros, cache hits y origen CLI/API/scheduled. read_diagnostics con entorno/país
explícitos es una consulta interna de operador. RunStatus y JSON mensual no añaden
campos ni enums. Una caída total de DB deja evidencia pendiente, sin fingir que
el diagnóstico se escribió.

El dispatcher HTTP manual invoca ahora el mismo flow Prefect; las solicitudes
programadas quedan para el runner explícito. Tasks y dispatcher conservan causas
transitorias; los fallos permanentes no se repiten indiscriminadamente. BPP_COUNTRY
puede aportar el país CLI sin flags; se elige el mes UTC anterior y se conserva
el calendario limitado a2027.

BPP_MAX_SOURCE_ROWS permite100000filas por SELECT de origen por defecto. Un COUNT
de hasta límite+1precede a la materialización dentro de la misma transacción
READONLY/RR; exceder el límite falla sin truncar. El adaptador vive en el pipeline,
sin modificar telemetría. Es un guard técnico inicial, no límite clínico ni SLA.
La validación de la nueva migración utiliza sólo PostgreSQL sintético aislado;
los entornos compartidos permanecen intactos.

El worker API aísla el arranque Prefect en un hilo con su propio loop y un pool
SQLAlchemy independiente para la misma URL DB autorizada. ASGI sigue respondiendo.
La cancelación detiene ese worker antes de la recuperación del dispatcher. La
API cierra sólo un servidor efímero creado por ella; servidores configurados o
preexistentes siguen siendo del llamador. El hijo de cálculo tiene hasta3intentos
por flow; transform no multiplica ese presupuesto. El dispatcher puede retomar
hasta3veces: máximo9intentos de cálculo. La consulta de estado toma el conteo
procesado del checkpoint de extracción autorizado incluso si una etapa posterior
falló.

## Parte 3: tasks KPI independientes y dashboard mensual

Los subflows existentes conservan inputs UUID y outputs int/string/int. El
coordinador pasa el recuento a `transform_subflow(expected_records_processed=...)`,
lo contrasta con el snapshot durable y valida/pasa el UUID de transformación a
carga. El marker PostgreSQL sigue siendo la prueba de éxito.

`metrics.py` prepara una vez los hechos canónicos y contiene las cuatro fórmulas
puras. `kpi_tasks.py` expone tasks distintas de coste, consumo, stockouts y caducidad;
el cálculo cacheado compone sus funciones `.fn` sin serializar eventos en Prefect.
`calculate_metrics(snapshot)` directo y el cálculo cacheado conservan campos,
aritmética Decimal exacta y hash del resultado.

Desde la raíz, con el entorno Python existente configurado:

```sh
python -m pytest tests/pipelines/test_pipeline.py
python data/pipelines/pipeline.py
```

Las unitarias no necesitan DB, API ni servidor Prefect. El CLI conserva requisitos
de configuración regional, controles sintéticos de cobertura y PostgreSQL aislado.
El backoffice Next `/next/reporting` consulta el endpoint mensual existente;
sólo direction/compliance con ambos ámbitos nacionales pueden leer el pack completo.
Ver [validación de preparación](../PIPELINE_PRODUCTION_REPORT.md) para resultados
sintéticos y límites. No autoriza uso clínico real.
