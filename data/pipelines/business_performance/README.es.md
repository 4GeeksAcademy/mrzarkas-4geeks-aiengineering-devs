# Pipeline de rendimiento mensual

La única implementación ETL vive en `src/healthcore_business_performance/`:
extracción, cálculo determinista, transformación, publicación atómica, revisiones,
backfill, reservas del worker, diagnóstico y flows/subflows de Prefect.
La API FastAPI central conserva HTTP, permisos, DTO, modelos SQLAlchemy
compartidos y contratos de origen. Es un paquete del mismo runtime, no otro servicio.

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
