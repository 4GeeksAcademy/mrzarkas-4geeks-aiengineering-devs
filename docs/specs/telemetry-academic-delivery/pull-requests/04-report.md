Academic delivery of the four telemetry exercises, based on the existing monorepo.
This PR is one stage of a sequential delivery. Earlier stages may appear in its
main comparison until they are merged; the exercise-specific commit is identified
in the delivery manifest. No automatic merge or academic approval is claimed.

The technical report contains three independent SQL/Pandas metrics:

| Metric | Operational question |
|---|---|
| events_per_day | Which types occur and how often each day? |
| error_rate_by_type | What fraction of each day's events of each type are errors? |
| api_latency_per_day | What is average response time by day and route? |

GET /telemetry/report accepts start_date/end_date, uses the last7UTCdays by default,
passes one half-open window to all metrics and caches each window for60seconds.
SQL filters relevant types/time; Pandas converts timestamp before grouping and
calculates metrics without loops. Authenticated engineering access is preserved.

Source lives in services/central-api/app/telemetry, an explicit packaging equivalent.
Actual JSON/report window and stored-event evidence are under evidence/. At least20
real browser events are verified. Auth-failure aggregation and visual dashboard are
optional and not implemented. This delivery excludes business reporting and Prefect.
