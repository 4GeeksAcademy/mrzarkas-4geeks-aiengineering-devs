# HealthCore — telemetry academic delivery

Four original exercises: plan, capture, storage and technical report. The source
of truth is unchanged docs/telemetry/ejercicio01–04.md. This dossier supplements the
existing implementation, explicitly separating project equivalences from literal
academic acceptance. Business Performance reporting/ETL/Prefect are excluded.

| Exercise | Exact requested PR title | Description |
|---|---|---|
|01|docs: telemetry design plan|pull-requests/01-plan.md|
|02|feat: telemetry event capture|pull-requests/02-capture.md|
|03|feat: telemetry event storage|pull-requests/03-storage.md|
|04|feat: telemetry report endpoint|pull-requests/04-report.md|

PRs are sequential against main; later branches contain prerequisite commits.
Merge earlier stages first after review. No automatic merge. See delivery.json for
branch/commit/PR links and stage-specific files. Storage itself already has merged
PR2/3; the new storage stage supplies current remediation evidence.

Evidence directory: real browser capture, SQL rows/schema, mixed-batch JSON,
technical report sample and isolated backend/frontend checks. Data are synthetic
supplies generated through actual application operations, never patients. Private
runtime credentials/state/dumps are excluded. SQL evidence preserves all8columns.
Optional auth-failure aggregation/dashboard are not delivered; see deviations.md.

Run qa/start_database.py, then qa/run_validation.py <private-state> --full in this
repository with the frozen Python environment. This creates only labelled tmpfs
PostgreSQL databases; never use existing volumes or real data. qa/live_validation.py
<private-state> --browser additionally runs actual temporary Next/Chrome/API/SQL.
Use nativeNode24 and clean frozen frontend modules; do not disclose private state.
Academic approval belongs to the reviewer. A submitted PR is not a passing grade.
