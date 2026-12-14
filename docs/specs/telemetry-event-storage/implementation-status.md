# Telemetry Event Storage — implementation and delivery evidence

Date: 2026-12-09. Scope: authorized local synthetic implementation only.
Branch: `feature/telemetryEventStorage`. Baseline/HEAD/main/origin main:
`5b7f17b90b9437cb40fa9ac2a5d1cc8f087952d1` (no new commit).

## Authorization and changes

The developer approved preserving frontend/models and revising TEL-STO-002/005
to TypeAdapter and the existing received-only ACK. After reviewing the concrete
SDD implementation scope (table/migration,internal sinks,isolated tests),the
developer answered «pues dale». This authorizes those local synthetic changes;
it is not a Compliance review,production/shared-stack rollout,commit,push or PR.

Implementation uses the existing API/pool/SQLAlchemy/asyncpg/Alembic dependencies.
New event ingress retains raw elements for individual validation against the
existing TelemetryEvent union. Explicit 39-type mapping conserves approved tags,
UTC timestamp,backoffice/info defaults and timing Decimal; user/session identity
is omitted. The PostgreSQL repository executes one VALUES multi-row INSERT in
one owned batch transaction. Receipt/logged stored count follows commit. Database
failure rolls back and returns503; authorization mismatches stay atomic403.

Migration0014 creates exactly the requested telemetry_events columns,CHECK and
timestamp/event_type B-tree plus tags GIN indexes. Earlier migrations,business
tables,frontend,event models,JSON contracts,key configuration,authentication
policies and dependency files are unchanged. Internal sink callable names are
preserved; only their implementations now delegate to the same storage service.
Queues,timeouts,triggers and business/audit independence remain unchanged.

Changes to existing tests reflect the authorized replacement of all-or-nothing
schema validation with per-element rejection and committed storage. Contract
fixtures use an explicitly named in-memory persistence double; new integration
tests use real PostgreSQL and never use that double to claim SQL verification.
The early oversized-body413 also now carries no-store,consistent with the
existing safe-error policy; focused tests were rerun after that last change.

## Executed validation

| Check | Actual outcome | Evidence |
|---|---|---|
| Storage unit/mapping/real DB focused |90 passed,exit0 | Three new test files; first isolated tmpfs stack |
| Complete backend regression |849 passed in 25.82s,zero skips,exit0 | [backend-tests.xml](backend-tests.xml),[backend-validation.log](backend-validation.log) |
| Final route/context/storage/mapping checks after no-store413 change |159 passed in 0.93s,exit0 | Exact command below; no functional storage change after full regression |
| Existing JS telemetry module |75 passed,0fail/skip,exit0 | node --test existing telemetry tests;819.132292ms |
| Existing Next tests with source read-only |73 passed in 3.10s,exit0 | Existing Node 24.21.0 QA image;9 Vitest files |
| Existing Next types:check and typecheck |PASS exit0 | Same read-only QA image; no snapshot/type regeneration |
| Migration fresh/upgrade/repeat/roundtrip empty |PASS | Fresh DBs0001→0014,0013→0014,repeated head,empty0014→0013→0014 |
| PostgreSQL actual schema/pool/permissions |PASS |16.x,8 columns/defaultUUID,CHECK,4 indexes including PK,JSONB/NUMERIC/TZ,queue pool returned; QA INSERT-only role |
| Chrome E2E business and technical capture |PASS | Next in/out201/201; legacy session/navigation HTTP200 ACK2; six served module assets matched SHA-256 |
| Independent SQL observation |VERIFIED | [e2e-result.json](e2e-result.json):2 movements,balance4,exact in/out+session/navigation events,tags allowlisted |
| Preservation |140/140 hashes unchanged | [baseline-manifest.json](baseline-manifest.json),compared to checkout and main |
| Git/diff |Only authorized service/tests/README/SDD changes | main and earlier phase branches unchanged; no commit or remote publication |

Counts overlap:90 focused cases are included in849;159 final focused checks also
overlap. They must not be summed as distinct backend tests. JUnit describes the
full regression before the isolated no-store413 improvement;159 focused checks
verify the final route revision. The SQL/mapping/sink code did not change after
the full/E2E validation.

### Commands actually executed

The runtime connection JSON was stored in a0600 temporary file, not in Git.
Executed adapters initially lived in `/private/tmp`; reviewed copies with
checkout-relative paths and a fresh-database guard are in [qa](qa/README.md).
Replace `<STATE>` below with the private state path printed by the start adapter.

```sh
services/central-api/.venv/bin/python /private/tmp/hc-telemetry-storage-db.py
services/central-api/.venv/bin/python /private/tmp/hc-telemetry-storage-run.py <STATE>
services/central-api/.venv/bin/python /private/tmp/hc-telemetry-storage-run.py <FRESH_STATE> --full
node --test uis/backoffice/operational-incidents/telemetry/tests/*.test.mjs
services/central-api/.venv/bin/python /private/tmp/hc-telemetry-storage-e2e-stack.py <STATE> <PREPARED_QA_NETWORK>
/opt/homebrew/opt/node@22/bin/node /private/tmp/hc-telemetry-storage-e2e.mjs <STATE>
services/central-api/.venv/bin/python /private/tmp/hc-telemetry-storage-observe.py <STATE>
services/central-api/.venv/bin/python /private/tmp/hc-telemetry-storage-cleanup.py <STATE> <OTHER_QA_STATE>
```

Final focused159 tests used the existing virtualenv from `/private/tmp`,with
`.env` reading disabled before importing app,APP_ENVIRONMENT=test,DATABASE_URL
empty and RAG disabled. This is a unit/contract run,not a second DB claim:

```python
import os,sys
from pathlib import Path
root=Path('/Users/arkaitz.bregel/personales/4geeks/4geeks-aiengineering')
api=root/'services/central-api'
sys.path.insert(0,str(api))
os.environ.update(APP_ENVIRONMENT='test',DATABASE_URL='',RAG_ENABLED='false')
from app.core.config import Settings
Settings.model_config['env_file']=None
import pytest
raise SystemExit(pytest.main(['-q','-p','no:cacheprovider',
    str(api/'tests/test_telemetry.py'),str(api/'tests/test_telemetry_context.py'),
    str(api/'tests/test_telemetry_storage.py'),str(api/'tests/test_telemetry_storage_mapping.py')]))
```

Existing Next validation ran this exact container command (no network,no install):

```sh
podman run --rm --network=none --pull=never --entrypoint sh -v /Users/arkaitz.bregel/personales/4geeks/4geeks-aiengineering/uis/backoffice/src:/app/src:ro -v /Users/arkaitz.bregel/personales/4geeks/4geeks-aiengineering/uis/backoffice/tests:/app/tests:ro -v /Users/arkaitz.bregel/personales/4geeks/4geeks-aiengineering/uis/backoffice/contracts:/app/contracts:ro localhost/healthcore-rag-backoffice-test:local -c 'node --version && pnpm test && pnpm types:check && pnpm typecheck'
```

## Acceptance matrix

| Acceptance criterion | Scope result | Verifiable tests/evidence |
|---|---|---|
| AC-STO-01 Git isolation/baseline |VERIFIED | Registered SHA,rama target,140 hashes,main/prior branch refs retained |
| AC-STO-02 Table/types/defaults/indexes |VERIFIED | test_real_schema_types_indexes_defaults_constraints_and_pool; migration logs |
| AC-STO-03 Valid/mixed/invalid batches |VERIFIED | test_http_actual_rows_partial_validation_and_single_bulk[5-0/3-2/0-4],test_internal_result_counts_after_persistence |
| AC-STO-04 Envelope/security no inserts |VERIFIED | test_real_envelope_security_and_unknown_properties_do_not_insert,context/CORS/body cases |
| AC-STO-05 One insert/transaction/rollback |VERIFIED | test_bulk_repository_emits_one_multirow_statement_and_none_for_empty,test_real_postgresql_error_rolls_back_entire_http_batch,transaction unit cases |
| AC-STO-06 Mapping/allowlist/metadata/UTC |VERIFIED |39 parameterized mapping cases,timing Decimal/nonfinite/size/unknowns tests,real DB projection |
| AC-STO-07 Inmutability and permissions review |VERIFIED_FOR_QA | No mutable routes;test_insert_only_database_role_can_store_without_update_delete; shared owner role not promoted as insert-only |
| AC-STO-08 Frontend/model/ACK compatibility |VERIFIED_FOR_EXISTING_SURFACES |140 unchanged hashes;75 Node+73Next+type checks;Chrome legacy actual module ACK2 with original headers |
| AC-STO-09 E2E source events |VERIFIED | Chrome Next movements201/201;legacy technical200;independent SQL confirms 4 exact events,2 business movements,balance4 |
| AC-STO-10 Regression |VERIFIED |849 complete PostgreSQL cases without skips;final159 after header-only change;75/73 UI checks |
| AC-STO-11 Honest states/evidence/diff |DOCUMENTED_VALIDATED | This report,SDD/ADRs/tasks,JUnit/log,read-only delivery review next |

All 6 Git,10 storage and 7 NFR requirements have the above design/test/evidence
coverage. TEL-NFR-005 additionally uses preexisting post-commit/rollback/source
and sink-failure tests in the complete regression. TEL-NFR-006 is checked by
absence of purge/retention automation and the explicit unapproved policy record;
there is no real retention execution. TEL-STO-002/005 use the developer-approved
revision,not the incompatible earlier literal formulations. PostgreSQL replaces
Supabase under ARCH-001; evaluator acceptance of a literal vendor requirement
has not been invented.

## Diagnosed attempts and limitations

Failures were investigated,not hidden: a new fixture initially used CLS instead
of approved cls; only the fixture changed. The first CREATE DATABASE command
combined two statements and was rejected transactionally; separate commands
fixed the QA adapter. Seeds initially used two asyncio loops with a shared pool;
the adapter now uses one loop and closes its engine. A historical test image had
Python under/app and lacked current RAG integration; the E2E reused the current
backend image with existing dependencies and read-only current app sources.

The first regression environment disabled telemetry or supplied regional keys
incompatible with assumptions in existing fixtures; only QA environment setup
changed. Reusing a failed suite's populated DB broke a legacy count assertion;
fresh databases were used thereafter. One100ms source capture missed an event
while E2E initialization ran concurrently; isolated repetition passed both US/UK
cases, and the definitive fresh full suite passed849. No producer timeout or
business/source code was changed to make that test pass.

Next's existing public config returned
`{"enabled":true,"endpoint":"http://0.0.0.0:3100/telemetry/events","environment":"test"}`
behind the tested proxy. The browser module correctly rejects an origin mismatch,
so Next general navigation capture did not connect. Inventory Next uses its
separate existing flow/server producers and works. Actual technical browser
capture was therefore verified through legacy,whose approved config uses the
external API origin. This is an observed prior frontend/proxy limitation; no
frontend,endpoint variable or infrastructure file was changed. Resolving it
requires separate approved scope and is not represented as a new capability.

Response-loss duplication remains possible: same eventId copies are stored as new
rows. Real physical network-response loss was not injected; current frontend
retry tests and DB duplicate tests demonstrate the risk. Queues remain ephemeral,
so confirmed storage does not imply capture-to-delivery durability. No UNIQUE,
UPSERT,broker,worker,analytics/query route,DELETE/purge or Supabase SDK added.

The QA INSERT-only role proves the repository needs only INSERT and denies
UPDATE/DELETE/TRUNCATE. It does not modify production/shared roles: table owners
can still have administrative powers. Before real use,review runtime/migrator
roles,privacy,retention and jurisdiction with Claire Whitfield. No real patient
data,international PHI transfer or Compliance approval occurred here.

## Readiness and delivery

Implementation:IMPLEMENTED / TESTED / VERIFIED_FOR_LOCAL_SYNTHETIC_SCOPE.
Git readiness:READY. Operational readiness:READY_WITH_CONDITIONS,including the
preexisting Next general capture issue and real-use governance/runtime gates.
The initial implementation used isolated QA stacks only. The developer later authorized activation in the existing synthetic local stack; [local-activation.md](local-activation.md) records its0014 migration,backend-only replacement,private recovery dump and HTTP/SQL smoke. [PR draft](pr-draft.md) prepared toward main,not published.
Commit,push,remote PR and merge require their separate approvals.

## Subsequent authorized local activation

2026-12-09: «continua» authorized updating the existing local backend/database after an explicit approval question. Migration0014 and the backend image are now active on localhost:8080. A mixed synthetic batch received7,stored5,rejected2; business tables and all other service containers remained unchanged. The backup stays private outside Git. See [activation evidence](local-activation.md). No commit,push,PR or frontend fix is included in that authorization.
