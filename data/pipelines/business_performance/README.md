# Business performance pipeline

The sole ETL implementation lives in `src/healthcore_business_performance/`:
extraction, deterministic metrics, transformation, atomic publication, revisions,
backfill, worker reservations, diagnostics and Prefect flows/subflows.
The existing central FastAPI app supplies HTTP adapters, authorization, DTOs,
shared SQLAlchemy models and approved source contracts. This is an in-process
package bundled with that application, not an independent service.

## Packaging and execution

The central API wheel includes this package with Hatch `force-include`; no new
third-party dependency or independent environment is introduced. Editable builds
bundle a snapshot of this external package: after changing its Python sources,
refresh it with `uv sync --frozen --reinstall-package healthcore-central-api`.
From
`services/central-api`, use the existing `uv sync --frozen` installation and:

```sh
uv run --frozen reporting-orchestrate --plan --at 2027-05-01T00:15:00+00:00
uv run --frozen reporting-orchestrate --country US --once
```

The CLI points to `healthcore_business_performance.local_runner:main`. The
runtime requires approved local development/test PostgreSQL, current migrations,
regional catalogs and trusted synthetic coverage controls. It never reads or
writes patient-level data. Missing coverage remains Incomplete; only2027 is
supported. No shared deployment or clinical/production use is approved.

## HTTP integration

`app.reporting.service` delegates to `healthcore_business_performance.requests`:

| Endpoint | Pipeline entry point |
|---|---|
| GET `/reporting/monthly-clinic-supply-performance` | `monthly_pack`: consistent published monthly output, no ETL during the request |
| GET `/reporting/pipeline-runs/latest` and GET `/reporting/pipeline-runs/{run_id}` | `run_status`: durable run/publication status |
| POST `/reporting/pipeline-runs` | `submit`: durable registration and202; `jobs.process_once` subsequently dispatches the ETL |

The Prefect worker runs `orchestration.business_performance_flow` with
`extract_subflow`, `transform_subflow` and `load_subflow`. Data adapters receive
an explicit session factory. The local worker adapter uses existing application
configuration; shared source/model imports do not reverse ownership of the ETL.
The pipeline request boundary raises `PipelineRequestError`; only the HTTP
adapter translates it to FastAPI responses. Existing report/analysis and source
contracts remain unchanged except the internal revision import location.

See `docs/specs/business-performance-pipeline/etl-relocation-review.md` for current
validation and scope. [Español](README.es.md).
