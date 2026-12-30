# Business performance pipeline

The sole ETL implementation lives in `src/healthcore_business_performance/`:
extraction, deterministic metrics, transformation, atomic publication, revisions,
backfill, worker reservations, diagnostics and Prefect flows/subflows.
The existing central FastAPI app supplies HTTP adapters, authorization, DTOs,
shared SQLAlchemy models and approved source contracts. This is an in-process
package bundled with that application, not an independent service.

## Current manual UTC month support

The authorized closure increment allows manual monthly CLI/API runs for closed
UTC months outside2027, with the same coverage, regional and source-quality guards.
`BPP_COUNTRY=US python data/pipelines/pipeline.py` selects the previous actual UTC
month. Environment configuration is explicit; the command does not load.env.
Months older than the existing two-month manual window still require backfill.
No valid publication is produced when trusted coverage is missing.

The shared source validator retains its2027default. The pipeline explicitly opts
into `utc-months-v1` for other years during extraction and the fresh publication
check; the policy is bound into snapshot identity. The original2027path is stable.
Holiday scheduling and advanced revision/batch adapters retain their prior scope;
manual aggregation does not infer holiday calendars. Earlier statements below
about2027-only manual execution are historical. See the Part2 closure review in
`docs/specs/business-performance-pipeline-part-02/` for executed evidence.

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

## Root CLI — initial increment (historical)

The installed package now provides a finite command from the monorepo root:

```sh
python data/pipelines/pipeline.py --country US --month-start 2027-08-01
uv run --project services/central-api --frozen python data/pipelines/pipeline.py --country US --month-start 2027-08-01
```

Use the configured Python3.12 environment and refresh the existing central API
installation after changing this external package. The script adds no sys.path
override, ETL copy or scheduler. It requires an explicit US/UK country and defaults
to the previous UTC month. Without a country or valid local/private runtime it
exits2; unsupported years or unclosed months also exit2. Only2027 is supported.
The process reads environment variables, without implicitly loading the root.env.
Existing development/test, loopback PostgreSQL and private local Prefect guards
remain mandatory; Cloud credentials/URLs are rejected rather than replaced.

The dispatcher persists/claims the same request as the API and runs the existing
Prefect flow. Exit0 requires a durable publication marker; Failed/Incomplete or
critical errors exit1, interruption130. Waiting is capped at30minutes as a local
recovery bound, not a business SLA. A repeated default CLI key recovers the same
request; use --idempotency-key with a new allowed key for another terminal run.
Use --run-id to recover a known run within the same country/window; it cannot
be combined with --idempotency-key. No authenticated HTTP permission is added.

The retry classifier now recognizes timeouts, connection loss and PostgreSQL
connection/serialization/deadlock codes through sanitized exception wrappers.
Configuration and arbitrary RuntimeError failures do not consume Prefect task
retry budgets. Existing2retries and1/5second delays remain. The durable dispatcher
has its separate existing3attempt bound. Optional evaluation, persisted caching
and their diagnostics were pending at this initial increment; the authorized
implementation is documented in the current section below. No formula or Part3 behavior is changed.

## Persistent calculation cache and secondary diagnostics

The synthetic resilience increment is authorized. Expiry Risk Count keeps
distinct lots per clinic/month; canonical flags are equivalent under one flag
per lot/clinic/month after identity deduplication. Existing KPI names and Part3
contracts remain unchanged.

`calculate_metrics_task` persists only the aggregate calculation as JSON, using
`cache_key_fn` and a one-hour expiration. Its key contains trusted source instance,
environment/country, UTC window, input/manifest/catalogue/policy hashes and
extraction/calculation versions. Fresh content invalidates the key immediately.
Prefect's durable key index and result files are stored together under
`BPP_CACHE_DIRECTORY/<environment>/<country>/{keys,results}`. The base must be
absolute and defaults to `~/.cache/healthcore-business-performance`. Both survive
ephemeral Prefect homes; no shared server or Cloud is required. Only aggregates
are persisted, with private leaf directories. Corrupt/missing results refresh
from verified checkpoints. Validation, staging, loading and metadata always run.

The non-critical `evaluation_snapshot_task` returns an aggregate publication
summary, using `return_state=True` with explicit inspection. Its failure preserves
Completed business output and CLIexit0. Migration0026 adds only
`reporting.pipeline_execution_diagnostics`: independent execution/task outcomes,
safe errors, cache hits and CLI/API/scheduled origin. `read_diagnostics(factory,
run_id, environment=..., country=...)` is a trusted local scoped read; public
RunStatus and monthly JSON do not gain fields or enums. A total DBoutage leaves
evidence pending rather than fabricating a successful diagnostic write.

Manual HTTP dispatch now invokes the same Prefect flow, while leaving scheduled
requests to the explicit local runner. Both task and durable-dispatch retries
recognize transient causes; permanent failures stop without blind repetition.
`BPP_COUNTRY` can supply the CLIcountry when flags are omitted; the previous UTC
month is selected, with the existing2027calendar restriction.

`BPP_MAX_SOURCE_ROWS` defaults to100000rows per source SELECT. A bounded COUNT of
at most limit+1runs before hydration inside the same existing READONLY/RR
transaction; exceeding the cap fails instead of truncating. The adapter lives in
this pipeline, without changing telemetry. This is an initial technical guard,
not a clinical workload limit or performance SLA. All new migration validation
is restricted to isolated synthetic PostgreSQL; shared environments remain unchanged.

The manual API worker isolates Prefect bootstrap in a thread with its own event
loop and an independent SQLAlchemy pool for the same authorized DB URL. ASGI
stays responsive. Cancellation stops that worker before dispatcher recovery.
The API closes only an ephemeral server it created; configured or pre-existing
servers remain owned by their caller. A failed calculation child exhausts at
most3attempts per flow; transform does not multiply that child's retry budget.
The durable dispatcher may resume up to3times, for at most9calculation attempts.
Status reads derive processed counts from scoped extraction checkpoints even
when a later task failed.

## Part 3: independent KPI tasks and monthly dashboard

The existing subflows keep UUID inputs and int/string/int outputs. The coordinator
passes the extraction count to `transform_subflow(expected_records_processed=...)`,
checks it against the durable snapshot, then validates and passes the transformation
UUID to loading. PostgreSQL publication markers still decide success.

`metrics.py` prepares canonical facts once and owns the four pure KPI formulas.
`kpi_tasks.py` exposes distinct supply-cost, consumption, stockout and expiry tasks;
the cached calculation composes their `.fn` functions without serializing events
into Prefect. Direct `calculate_metrics(snapshot)` and cached outputs retain the
same fields, exact Decimal arithmetic and output hash.

From the root, in the existing configured Python environment:

```sh
python -m pytest tests/pipelines/test_pipeline.py
python data/pipelines/pipeline.py
```

Unit tests need no database, API or Prefect server. The CLI still needs approved
regional configuration, synthetic source controls and isolated PostgreSQL. The
Next backoffice `/next/reporting` reads the existing monthly reporting endpoint;
only direction/compliance with both country scopes can read a complete pack.
See [production-readiness validation](../PIPELINE_PRODUCTION_REPORT.md) for the
executed synthetic checks and limits. This does not authorize real clinical use.
