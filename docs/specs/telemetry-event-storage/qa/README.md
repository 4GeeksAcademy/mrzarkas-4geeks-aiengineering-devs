# Isolated telemetry storage QA

These adapters preserve the executed harnesses with checkout-relative paths.
They use existing dependencies/images, synthetic data and newly labelled tmpfs
PostgreSQL containers only. They never read `.env`, mount existing database
volumes or update frontend files. Connection state contains ephemeral secrets,
stays in a mode0600 temporary file and must never be committed or printed.

Run from the monorepo root with Podman available and the existing API virtualenv.
`start_database.py` prints a new state-file path. Assign that path to the
task-specific variable below; it is not an environment configuration file.

```sh
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/start_database.py
HC_TEL_STATE=/path/printed/by/start_database/connection.json
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/run_backend.py "$HC_TEL_STATE" --full
```

Use a fresh container for a complete suite: legacy tests assume initially empty
business tables. Preparation refuses a non-empty database; `--prepared` skips
setup and the destructive empty-table migration roundtrip. Never bypass this
guard for a shared database. The runner enforces zero skips and writes
`backend-tests.xml`; repeated runs update that evidence, so preserve prior
results before rerunning. NullPool is used only inside the legacy regression
process to support its multiple `asyncio.run` calls; actual storage integration
tests explicitly verify the application-compatible queue pool.

For browser QA, finish database-heavy regression first to avoid interfering
with pre-existing100ms producer deadlines. A separate E2E database/network is
created with read-only app sources and existing backend/Next/Nginx images:

```sh
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/start_e2e_stack.py "$HC_TEL_STATE"
node docs/specs/telemetry-event-storage/qa/browser_e2e.mjs "$HC_TEL_STATE"
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/observe_database.py "$HC_TEL_STATE"
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/cleanup.py "$HC_TEL_STATE"
```

The browser harness requires an existing supported Node20+ and Playwright plus
installed Chrome. The tested Next runtime uses Node24; the browser harness used
the installed Node22 binary. No new package is installed by these adapters.
Chrome uses a temporary headless profile without traces/video/screenshots.
The test performs in/out through Next and technical capture through the existing
legacy interface. The independent observer verifies business balance4,exact
event identities and allowlisted tags. It does not fix the existing internal
origin returned by the Next general telemetry config route.

`start_e2e_stack.py` can resume an already prepared QA network using an optional
second argument, only after verifying it belongs to this run. Do not use that
option to target an unrelated network. Cleanup stops only labelled, prefixed
resources created by these tests; shared services and volumes remain intact.

Spanish guide: [README.es.md](README.es.md). Execution evidence and limitations:
[implementation-status.md](../implementation-status.md).
