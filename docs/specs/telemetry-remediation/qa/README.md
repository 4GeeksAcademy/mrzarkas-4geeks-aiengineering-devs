# Reproducible isolated validation

Reporting HTTP: `--reporting-api` tests real ASGI/lifespan worker, registry controls,
scoped JWT, precise numeric JSON,202/idempotence/poll and recovery. `--full` includes
it on fresh fixtures. `--prepared --reporting-replay` verifies historical receipt
replay after the execution window expires. Server clock is explicit synthetic QA
only; no HTTP clock/control field.0023 creates request/registry auxiliaries. Do not
repeat fixture-heavy checks against populated months. No shared-volume deployment.

Publication: `--publication` exercises internal publisher/leases/fencing on fresh
QA fixtures; `--full` includes it against another fresh instance. Migration0022
creates monthly destination and publication metadata only. The QA helper declares
complete synthetic coverage and reconciles explicit fixture inventory counts,
never operational coverage from silence/captures. Tests reuse known synthetic
months without changing source history; do not rerun the suite on used fixtures.

Metric transformation: `--transformation` runs pure golden checks plus output
staging/fault/restart cases on fresh monthly fixtures; `--metrics` runs only pure
checks and is safe with `--prepared`. The full runner includes both. Migration0021
creates output checkpoints/staging only, not a monthly publication. Fixture cost
text must match the extractor's canonical representation, including scientific
notation where appropriate; the final staged value preserves exact Decimal money.

Extraction staging: `run_validation.py "$HC_TEL_STATE" --extraction` runs the
input-staging checks on fresh monthly fixtures; `--full` includes them with all
backend tests on another empty QA instance. Migration0020 creates reporting
auxiliaries only. Explicit source/receipt fixtures remain synthetic; source reads
are READ ONLY and Inventory history guards stay enabled. The golden comparison
test uses verified-snapshot values, not UPDATE/DELETE of immutable business history.

Source closure: `run_validation.py "$HC_TEL_STATE" --closure` runs the closure
tests and migration0019 against newly empty QA databases, writing
`business-performance-pipeline/source-closure-tests.xml`. Use fresh data for a
complete rerun: month fixtures are intentionally retained. The receipt-clock
fixture uses January2027 facts/March2027 receipts without changing domain/host
clocks. `--prepared --closure-ack` adds a July fixture for a lost acknowledgement
after real commit and writes separate `source-closure-ack-tests.xml`; do not reuse
that July fixture for another run. All controls are explicit synthetic evidence,
not operational attestations. No HTTP endpoint or schedule is activated.

Use the existing storage QA start_database.py to create a new labelled PostgreSQL16 tmpfs container, then run this script with its private state-file path. No .env or existing volume is read. `--full` runs the complete API suite on fresh synthetic databases; `--prepared` upgrades existing QA-only databases and runs focused checks. XML evidence is stored in this remediation folder.

```sh
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/start_database.py
services/central-api/.venv/bin/python docs/specs/telemetry-remediation/qa/run_validation.py "$HC_TEL_STATE" --full
```

Set HC_TEL_STATE to the printed state path, never its secret contents. Baseline used the same historical runner on unchanged6328b4a with XML redirected to baseline.xml. Legacy asyncio.run tests use NullPool in the full runner; telemetry integrations explicitly use the application queue pool. Down/up migrations run only on initially empty isolated upgrade database. No shared-data migration or destructive cleanup is authorized.

`live_validation.py` uses the same private state to create a new synthetic database, upgrades a populated0014 table to0015, and launches a temporary native Uvicorn server. It performs real HTTP in/out operations, technical production, batch replay/conflict capture and reporting, then compares report totals to independent SQL counts. It closes its server; database remains inside this QA container. No browser/DevTools evidence is implied.

The approved supply extension adds verify_legacy_upgrade.py for existing item/lot/movement metadata, and live_validation.py --browser for real Next/Chrome/SQL validation. RequireNode24 onPATH (orHC_NODE_BINARY) and the native packages already locked for this OS. A missing platform binding can be prepared outside the repo; never remove node_modules by inference. Browser uses a temporary source copy and sync-assets, preserving workspace.next/env/AGENTS. Two Nginxtelemetry locations are forwarded byPlaywright to the actual API with original requests/responses, not stubbed. No secrets/trace/video/screenshots. Next's observed advisory nudge is retried once without upgrading dependencies; security review remains separate.

`live_validation.py --coverage` additionally compares persisted inventory facts with canonical captures in a read-only regional snapshot and writes counts to business-source-coverage.json. It reports incomplete legacy fields separately and never establishes global completeness for expiry or rejected attempts.

Set HC_VALIDATION_NODE_MODULES to a clean frozen node_modules installation when workspace modules are preexisting. The browser runner checks its Next version against the approved package.json before startup. Keep Turbopack build dependencies inside the temporary build root; external symlinks are suitable for the Webpack browser harness only.

`live_validation.py --outbox-restart --browser --coverage` injects a synthetic outbox
publication failure into the first native API process, confirms committed pending
facts, restarts a real second process against the same QA database and verifies
delivery without repeating movements. The standard browser and coverage checks then
run with the locked Next version. No shared state or real data is used.

The five-event restart fixture uses a scanner-only synthetic clock advanced one day
in both processes to make a31-day existing date eligible. Normal domain operations
keep their clock; no stock read or catalog date edit generates that flag. The browser
then verifies current UI and actual SQL. This is explicit test-time simulation, not a
production environment setting or approved business calendar.
