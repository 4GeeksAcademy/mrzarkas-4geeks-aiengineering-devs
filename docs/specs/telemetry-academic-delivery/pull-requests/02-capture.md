Academic delivery of the four telemetry exercises, based on the existing monorepo.
This PR is one stage of a sequential delivery. Earlier stages may appear in its
main comparison until they are merged; the exercise-specific commit is identified
in the delivery manifest. No automatic merge or academic approval is claimed.

All5mandatory facts are produced by authorized supply operations:

| Event | Producer / triggering component |
|---|---|
| inbound_order_created | Inventory movement service, after authorized incoming order |
| outbound_order_created | Inventory movement service, after authorized outgoing order |
| stock_threshold_triggered | Inventory threshold transition |
| direct_stock_edit_rejected | Inventory request validation with authorized scope |
| supply_expiry_flagged | Regional expiry scanner with durable progress |

Frontend TelemetryProvider/TelemetryService capture real navigation, errors and
performance; Inventory UI operations generate the server facts. The service owns
envelope/context, batching20events/10seconds and retries. Additional WebVitals/auth
instrumentation is partial, not claimed complete. Outbox/ledger are included here
as prerequisites for reliable capture against the already-existing storage API.

Evidence: actual Chrome navigation batch20/200, canonical5facts verified withSQL,
automated network trace and real HTTP JSON under evidence/.
Native DevTools screenshot could not be obtained: see visual equivalence in
deviations.md. It is not represented as a manual DevTools capture. Secrets not included.
The current real endpoint supersedes the historical stub (previous merged storage).
