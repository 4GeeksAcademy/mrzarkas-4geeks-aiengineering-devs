Academic delivery of the four telemetry exercises, based on the existing monorepo.
This PR is one stage of a sequential delivery. Earlier stages may appear in its
main comparison until they are merged; the exercise-specific commit is identified
in the delivery manifest. No automatic merge or academic approval is claimed.

The plan documents44distinct event types:5mandatory supply facts and39additional
legacy types. Categories cover inventory/business, authentication, performance,
errors, navigation and audit/integrity. Hypotheses, decisions, allowlists and
stream/batch choices are in docs/telemetry/telemetry-plan.md and the JSON schemas.

The hardest design choice was preserving the browser1.3 contract while adding the
canonical supply vocabulary through independent server-only1.4 contracts. This
keeps historical events compatible and stock/cost facts server-authoritative.

Sources: unchanged ejercicio01.md. See catalogue.json, deviations.md and README.
