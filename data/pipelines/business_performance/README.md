# Business performance monthly pipeline — local synthetic runtime

The executable orchestration is packaged in the existing central API's
`app.reporting.orchestration` and `app.reporting.local_runner`; do not duplicate
ETL or API code under a second service. The approved conceptual design below is
historical; current code/evidence live in the reporting module and
`docs/specs/business-performance-pipeline/orchestration-*`.

From `services/central-api`:

```sh
uv sync --frozen
uv run --frozen reporting-orchestrate --plan --at 2027-05-01T00:15:00+00:00
uv run --frozen reporting-orchestrate --country US --once
```

The last command requires explicitly configured local development/test PostgreSQL
with current migrations/catalogues and trusted synthetic controls registered via
`app.reporting.jobs.register_control`. It registers eligible requests and dispatches
one. Omit `--once` to keep this opt-in regional loop running; use a separate UK
process. Schedule day1 00:15UTC/two-month reopening/2027 only; missing source
coverage remains Incomplete. Source reads are immutable; output is exact numeric
reporting tables/markers, never raw datasets. Prefect home/server are temporary and
local, no Cloud/shared deployment. Production, real governance and clinical data
are outside this delivered prototype. Manual HTTP execution keeps the existing
202/status contract. See the module README for recovery and retry bounds.

Part2 technical acceptance and the prepared subflow scope are documented in
`docs/specs/business-performance-pipeline/part2-delivery-review.md` and
`part3-preparation.md`. Part3 has not been implemented. Use the existing durable
contracts and four KPI; do not add another ETL, API, UI, currency conversion or
shared deployment through this preparation. [Español](README.es.md).

## Part3 runtime

The coordinator now runs three child flows, reusing the same tasks and durable
IO contracts. Child relationships are recorded by local Prefect; PostgreSQL
checkpoints and publication markers remain the source of truth after restart.
`app.reporting.board_pack.prepare_board_pack` returns board-readable Markdown
from the existing complete monthly service, with separate USD/GBP tables. It
adds no UI, export daemon, endpoint or dependency. See Part3 implementation and
delivery evidence in the SDD; the joint Part2/Part3 PR is reserved for the end.
