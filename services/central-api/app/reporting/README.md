# Local synthetic Prefect orchestration and reporting

## Current ETL location

ETL and flows live in `data/pipelines/business_performance/src/healthcore_business_performance/`. The central API retains HTTP, policies, DTOs and shared models. `app.reporting.service` translates HTTP errors and delegates to `healthcore_business_performance.requests`: `monthly_pack`, `run_status` and `submit`. POST keeps202; the worker executes the durable request later. There is no duplicate ETL. Hatch force-include bundles the package into the API wheel; pytest adds its src and Docker copies the directory. Earlier preparation statuses describe history before this relocation.

`reporting-orchestrate --plan --at 2027-05-01T00:15:00+00:00` prints the UTC
schedule, two eligible closed months and ratified regional/global deadlines without
connecting to PostgreSQL or Prefect. Run commands from services/central-api using
the frozen uv environment (`uv run --frozen reporting-orchestrate ...`).

`reporting-orchestrate --country US --once` registers this month's eligible
requests and dispatches one due regional job. Omit `--once` for the explicit local
loop; run a separate process for UK. Only development/test with loopback PostgreSQL
is accepted. The process creates a private temporary Prefect home/server, forces
Cloud URL/key off, disables analytics/API logs/result persistence and stops its
server on exit. No shared server, deployment, workpool or background daemon installed.

`orchestration.business_performance_flow(run_id)` has three real tasks: extract,
transform and load; UUID-only inputs and small safe results. Durable requests own
identity/status, SKIP LOCKED/worker CAS own execution and the committed PostgreSQL
publication marker alone proves Completed. Scheduled requests use `mode=scheduled`
in the existing internal table; HTTP manual/backfill contract is unchanged. The
manual API dispatcher excludes scheduled jobs; the local Prefect runner can also
recover due manual jobs in its selected country. Retry transient tasks up to3
attempts with1/5sec delays; permanent missing coverage produces Prefect Failed and
request Incomplete. Worker claim600sec for this bounded local path with token-checked renewal; publication
lease/fencing unchanged. No event payload/actor/connection/control is a task param.

Schedule semantics: day1 00:15UTC, catch up current trigger only, two closed2027
months, stable identity per trigger/country/target. Repeated ticks reuse terminal
receipts; next trigger creates new revisions in the reopening window. A busy manual
window is retried on another tick. Missing coverage requires registered evidence
and a new supervised manual request; zero is never inferred. No deadline alarm or
business SLA guarantee. Public reference covers2027 only; new scheduling in2028
blocks (including the December2027 run) until its calendar is approved. Already
registered jobs remain recoverable. Real governance/clinical deployment not approved.


## HTTP reporting and manual dispatch

| Route | Behavior |
|---|---|
| GET `/reporting/monthly-clinic-supply-performance?month_start=YYYY-MM-01` | Exact briefing DTO, numeric Decimal costs, both countries in one consistent snapshot; default latest common complete month |
| GET `/reporting/pipeline-runs/latest?country=US` | Latest visible request/publication status; optional country cannot grant scope |
| POST `/reporting/pipeline-runs` | Closed body month_start/month_end/country/mode and Idempotency-Key;202/Location after durable registration, without waiting for ETL |
| GET `/reporting/pipeline-runs/{run_id}` | Poll visible request/publication; out-of-scope/unknown UUID404 |

Existing signed JWT jurisdiction_ids are mandatory: read roles direction/compliance
need US+UK; status adds technology/admin, filtered to their scope; run technology/
admin, single-month backfill admin only. This local route policy implements the
ratified synthetic matrix; global auth capabilities/token issuance are unchanged.
Empty scope denies.401/403/404/409/413/422/503 are sanitized and private/no-store.
GET never triggers ETL, unknown fields/query/body rejected, access logs keep a route
template/status rather than arbitrary URL values. Cross-origin CORS/ingress/UI
configuration was not changed; use existing same-origin/API clients.

New0023 stores requests and server-only synthetic source controls. Internal
`jobs.register_control(factory, control)` is a trusted operator/test function,
with no HTTP equivalent. No control means Incomplete, never zero. Lifespan starts
a durable local development/test dispatcher: SKIP LOCKED/worker token/retry bounds,
recovery after process loss, actual extraction/transform/publication and status
confirmation from committed markers. This is manual dispatch, not a monthly
schedule/Prefect deployment. Calendar reference covers2027 only; POST checks UTC
closed months and the two-month window, older single-month backfill requires a
registered manual-evidence control. HTTP accepts neither controls nor a fake clock.

Same actor/key/parameters returns the original202 Pending receipt, even if the
status URL is already Completed/Incomplete or the execution window has expired;
it does not request another execution. Changed parameters or another active request
for the same window409. A new key is needed for a new run after a terminal result.
The original receipt remains recoverable after an unknown registration commit ACK.
Normal JWT issuance already accepts jurisdiction_ids; no new issuer or scope fallback.

## Monthly publication

`publication.publish_business_metrics(factory, run_id, evaluated_at=...)` publishes
one regional month from verified output (new Alembic0022). Synthetic evaluation
clocks are explicit QA controls; normal callers default to UTC now. Source is
scanned read-only again under a durable lease; changed/incomplete hash, old snapshot,
scope/catalogue conflict or expired fence rejects publication. Later source changes
require a new revision; sources are not assumed to freeze.

`acquire_window`, `renew_window` and `release_window` use PostgreSQL time and
owner/token CAS; recovery increments the fence. Publisher locks lease/month state,
replaces metrics via `ON CONFLICT(clinic_id,month_start)` preserving UUID, and commits
destination, Completed marker and generation/watermark together. Rollback keeps
the last valid month. `read_publication` resolves unknown commit ACK and historical
run confirmation; same-run retry does not increment generation.

`read_month` pins one complete country/month generation in READ ONLY REPEATABLE
READ and verifies every row against staged output. It never emits a partial pack
or sums currencies. Environment/source-instance binds to the physical destination
month; conflicting catalogues need explicit future disposition, without DELETE.
Extraction/transformation checkpoints remain immutable; publication marker is
the proof of Completed. Synthetic only: local Prefect/monthly scheduling described above; no production
grants or clinical approval. Multimonth backfill and real governance remain future.

This module implements extraction, pure KPI calculation and durable staged output.
It is packaged normally inside the existing central API `app`, with the reporting
router, manual dispatcher and opt-in local Prefect runner; no standalone API or shared deployment.
Future `data/pipelines/business_performance` orchestration can delegate to these
IO functions and pure calculation without changing their contracts.

## Metric transformation

`metrics.calculate_metrics(snapshot)` is pure: it revalidates the extracted
snapshot/controls/hashes, deduplicates identical facts, blocks conflicting ones,
and produces one row per covered clinic/UTC month. Formulae: SUM of inbound
`total_cost` in Decimal; COUNT of unique outbound events with the two approved
department counts reconciled; distinct activation episodes; distinct flagged
lots. USD/GBP stay separate. Costs never use current catalogue prices or floats.
NULL/NaN/missing cost/department/episode/lot or incomplete activity never becomes
zero. A clinic with explicit complete coverage and no activity gets a zero row.

Money retains source NUMERIC(18,6)/(38,6) precision; arithmetic traps precision
loss and does not round to cents. Counts fit PostgreSQL INTEGER. Stable row order
and `output_hash` ignore run IDs, input order and clock. Department details are
reconciliation evidence, not extra KPI rows. Input, calculation and output hashes
retain distinct lineage responsibilities.

`transformation.transform_business_metrics(factory, run_id)` reads the durable
extracted snapshot and commits `pipeline_transformations` plus every
`pipeline_run_outputs` row together (new Alembic0021). `(run_id,version)` arbitrates
concurrent retries. `load_output` verifies row count, country/month/currency,
department totals and hashes; use it after unknown commit ACK or process restart.
Rollback leaves no output checkpoint/partial rows. Extraction and earlier
generations are unchanged. `Transformed` is a staged checkpoint, not Completed or
publication. Monthly publication is separate; no Prefect/router/grant changes.

`extract_business_events(factory, run_id=..., environment='test', country='US',
month_start=..., control=..., evaluated_at=...)` takes an explicit authorized
synthetic factory/control and returns an internal SnapshotRef. Countries remain
separate. Source reads share the closure's READ ONLY REPEATABLE READ transaction;
no earlier Complete manifest is used to certify a fresh source read.

New Alembic0020 creates `reporting.pipeline_runs` and `pipeline_run_inputs` only.
One write transaction reserves the run UUID and commits the manifest and all
deduplicated inputs. `Extracted` certifies that checkpoint; `Incomplete` records
reasons and stages no usable inputs. Neither is a KPI publication or Completed
flow. Extraction generations remain immutable; destination, publication watermark
and window lease/fence are separate objects.

Replay the same UUID/parameters to retrieve the original checkpoint; changed
scope/control parameters raise `ExtractionConflict`. After an unknown commit ACK,
`load_snapshot(factory, run_id)` resolves durable state and verifies manifest,
counts and content hashes. A rollback leaves no run/manifest/partial inputs. A new
UUID is required to observe changed source data or retry an Incomplete generation.

Inputs store source/event IDs and normalized whitelisted supply data, never raw
tags, actor, message, reason, patient or connection credentials. Duplicate semantic
facts count once; Decimal costs remain strings without a float intermediate;
event time determines month. The control's expected clinics are retained for a
zero-row calculation. Computation uses only these immutable inputs.

`compare_snapshots` reports added/removed/changed semantic inputs and affected
clinic-month partitions. It rejects cross-environment/country/source-instance
comparisons; it performs no repair, automatic backfill or publication.
Inventory history guards remain enabled. Conflicting telemetry revisions block
closure; comparison of already verified snapshots is not approval to rewrite
immutable movements or to publish an Incomplete source revision.

Validation: isolated tmpfs PostgreSQL only, with `--transformation` on fresh
fixtures or `--metrics` for pure golden checks. Full suite includes these tests.
For extraction use
`docs/specs/telemetry-remediation/qa/run_validation.py <private-state> --extraction`
on fresh fixtures, or `--full` on another fresh instance. Tests preserve their
monthly fixtures; do not rerun them against populated monthly data. Explicit
synthetic2027 clocks exercise the approved calendar, not current real operation.
Source materialization/real coverage acquisition, scale bounds, actual permissions,
retention and legal review remain pending. [Spanish](README.es.md).

## Trusted multi-month backfill

`healthcore_business_performance.backfill.reprocess_months` reuses extraction, transformation and
publication for an explicit list of closed 2027 months. Call it only from the trusted
local operator boundary, with a batch UUID, one country/environment/source and
manual-evidence controls for each month. It adds no HTTP route or permission grant.
Stable per-month UUIDs resume verified checkpoints; changed controls for the same
UUID are rejected. Use a new batch UUID to observe a new source revision.

Each month commits independently. The returned batch is Completed only when every
requested month has a confirmed marker; missing control produces Incomplete and
never a zero publication. Successful months survive retry/restart without another
generation. `changed_months` selects both old/new partitions from verified snapshots;
`reprocess_changed_snapshots` rescans their real sources. It does not authorize or
perform source UPDATE/DELETE, resolve conflicting revisions, or provide an atomic
transaction across months. Those correction semantics remain pending.

The local 0022table retains the ten briefing columns plus four lineage columns
(run_id,calculation_version,source_manifest_hash,publication_generation). This is
an explicit schema deviation, not a literal ten-column implementation.

## Normalized monthly contract and source revisions

New0024 preserves the fourteen-column release table as
monthly_clinic_supply_performance_legacy, copies the same UUIDs/values into the
exact ten-column monthly table, and stores lineage separately. It rejects active
publishers; populated downgrade is refused. Apply only through an explicitly
authorized migration operation; this delivery validates disposable databases.
Publisher/reader preserve atomicity and internal lineage projections.

The developer ratified explicit-source-hash-v1 for synthetic corrections. Controls
may carry an ordered revisions chain and projected_expected per clinic. Each
revision points to a verified canonical source_run_id/semantic_key/from_hash and
evidence. Only coherent inbound cost, UTC date, same-country clinic and approved
department may change. Original Inventory and telemetry facts are never written.
Both origin/target months require the same chain and manual controls; the source is
revalidated in one RO/RR snapshot before the projection is published. A fresh
canonical anchor is required if source changes. Missing/wrong hashes, scope,
coverage or months remain Incomplete. No void/refund/FX or quantity/type changes.
Controls without revisions preserve their prior serialization/hash.

## Worker liveness and cancellation

The dispatcher renews its existing PostgreSQL reservation every 30 seconds using
the database clock, environment/run/token/status CAS and an unexpired lease.
The manual duration stays 120 seconds and the local Prefect duration 600 seconds.
An expired or replaced token is never renewed. Renewal is bounded to 10 seconds.
Renewal failure cancels cooperative
local work; it cannot confirm Completed from an executor result. This is internal
liveness, without new HTTP fields, migrations or audit records.

Cancellation stops work and renewal. Recovery checks the committed publication
marker and releases only the cancelling worker's live token: Completed when the
marker exists, otherwise Pending for the same UUID/checkpoint retry. At the third
attempt it becomes Failed/RETRIES_EXHAUSTED instead of an unclaimable Pending. If the DB is
unavailable, expiry handles recovery. Existing retry limits still apply. This is
cooperative cancellation; it does not guarantee stopping blocking code or remote
processes. Publication fencing/transactions remain separate controls.

Calendar references remain explicitly limited to 2027. Missing years block new
scheduling; they do not block recovery of registered requests. No production SLA,
shared deployment, Cloud, patient data or source writes are introduced.

The full isolated backend suite includes `tests/test_business_liveness.py` and
the existing real Prefect tests. Run only via the gated synthetic tmpfs QA harness,
with a fresh instance for each full run. Never point these integration tests at
a shared or populated operational database. The T14 plan and delivery evidence
live in `docs/specs/business-performance-pipeline/liveness-*`.

## Durable Prefect correlation and operator diagnostics

New Alembic0025 adds `reporting.pipeline_executions` and a nullable
`pipeline_requests.heartbeat_at`. The worker records that timestamp using the DB
clock in its claim/renewal transaction. Old reservations remain nullable. No API
DTO changes. The new migration refuses a downgrade that would lose execution or
heartbeat metadata; this increment migrates disposable QA only.

Every local Prefect flow persists its actual flow-run UUID before executing the
three tasks and records a categorical terminal observation. Replaying the same
external UUID is idempotent; another Prefect execution of the same business run
remains a separate observation. No payload, actor, worker token, patient data or
free-text exception is stored. Execution correlation is operational metadata, not
a legal audit record or a completion certificate.

At the trusted local operator boundary use:

```python
await inspect_run(factory, run_id, environment="test", country="US")
```

Import `inspect_run` from `healthcore_business_performance.observability`. Both scope arguments are
required; a different scope returns None. It reads verified snapshots/outputs and
the publication marker, returning phase, counts, versions/hashes, generation,
heartbeat/lease and historical Prefect identities/statuses/times. It returns no
events, raw controls, actor or connection details. Completed requires a marker;
forged Completed metadata is Unconfirmed. A Running observation with an expired
worker lease remains visibly stalled, without inventing a transition after a
process crash. Cancellation releases only the current worker and closes its
Running observations in the same transaction. A publication already committed
remains authoritative even if an execution observation failed.

No HTTP route, role grant, Cloud, shared dashboard, SLA alert or production
retention policy is added. Calendar remains the ratified synthetic 2027 profile.
Tests include real Prefect replay/gap/cancellation and scoped restart diagnostics.

## Part2 technical closure

The internal WORKER_INTERRUPTED request code is translated to the existing
STORAGE_UNAVAILABLE public polling value. Cancelled requests can be polled as
Pending/HTTP200; the closed RunStatus schema is unchanged. Prefect execution
metadata retains the internal interruption detail.

Final acceptance includes an explicit12-clinic synthetic roster (9US/3UK),
backlog facts from two months, equivalent weekday activity and capture gaps.
Daily histograms are QA evidence, not an automatic anomaly detector or a measured
ingestion-latency SLA. Source events, telemetry reporting and public DTOs stay
unchanged. See the Part2 acceptance matrix and Part3 preparation in the SDD.

## Part3 child flows and board pack

The coordinator calls `extract_subflow`, `transform_subflow` and `load_subflow`.
Each child receives only the business UUID and delegates to one existing task.
Task retries/timeouts and durable IO contracts are unchanged; child flows add no
retry layer or result persistence. Permanent coverage failures propagate as
Incomplete. The coordinator confirms a PostgreSQL marker after the load child;
a Completed child alone cannot certify a publication. Replay reuses the marker.

```mermaid
flowchart LR
    P[Coordinator: run UUID] --> E[Extract subflow]
    E --> T[Transform subflow]
    T --> L[Load subflow]
    E -.-> ET[Existing extract task]
    T -.-> TT[Existing transform task]
    L -.-> LT[Existing load task]
    LT --> M[(PostgreSQL publication marker)]
```

Prefect records parent/child relationships. PostgreSQL continues to correlate the
coordinator UUID; no migration or new API fields are added. Operators can inspect
the same verified checkpoints/marker with `inspect_run`. A cancelled worker
retains the existing lease/CAS recovery and execution metadata behavior.

At the trusted local operator boundary, `board_pack.prepare_board_pack(factory,
"test", month_start)` formats the existing complete monthly service response as
Markdown. `render_board_pack(report)` is formatting only and does not prove
publication. The pack contains month and four KPI per clinic, with separate
US/USD and UK/GBP tables and exact Decimal text. Missing country publication,
invalid currency, duplicate clinic or invalid month cannot produce a valid pack.
No sums across currencies, raw events, actors or credentials are included.

The module returns text; it installs no export daemon, UI, route, permission or
external integration. A caller explicitly decides where to save/share a pack.
All examples/tests are synthetic; public reporting contracts and calendar2027
remain unchanged. Push and the joint Part2/Part3 PR stay deferred until the end.

## Current synthetic resilience increment — 2026-12-30

Migration0026 adds independent operational diagnostics, preserving the monthly
table and all public DTOs. Manual lifespan dispatch uses Prefect with manual_only
selection; scheduled requests remain opt-in through the local runner. The same
existing development/test, loopback and private Prefect guards apply.
The calculation task has content/version-aware persistent caching; its regional
key index and aggregate JSON survive ephemeral servers. Optional evaluation
failures are recorded separately and preserve successful publications.
Use the pipeline's bilingual README for BPP_CACHE_DIRECTORY, BPP_COUNTRY, source
read bounds and root CLIcommands. Older persistence/dispatcher descriptions below
record earlier increments; no production/clinical approval is granted.

Manual Prefect execution runs outside ASGI with an independent loop/DB pool for
the same factory URL. Cooperative cancellation completes before lease recovery;
only an API-owned ephemeral server is closed. Processed counts use a matching
country/environment/window extraction checkpoint after later-stage failure.
## Current manual month closure

Manual requests and the root CLI accept closed UTC months outside2027 using an
explicit internal source-validation policy. The public body, DTOs, permissions,
two-month manual window and backfill requirements are unchanged. Holiday scheduling
and advanced revision/batch adapters retain their existing scope. Earlier2027-only
manual descriptions are historical. See the data pipeline README and the
Part2 closure review for the real-clock CLI–SQL–HTTP test and regression evidence.

## Monthly backoffice consumer

The existing monthly GET is now consumed by the Next backoffice `/next/reporting`.
The frontend proxy allows only this reporting read; submission and status routes
are not exposed by that view. Backend DTOs, errors, `private, no-store`, and the
signed direction/compliance policy requiring US and UK scopes remain unchanged.
The page formats persisted clinic-month values; it does not run ETL or calculate
KPIs. See `data/pipelines/PIPELINE_PRODUCTION_REPORT.md` from the repository root
for the synthetic CLI/SQL/HTTP/dashboard validation.
