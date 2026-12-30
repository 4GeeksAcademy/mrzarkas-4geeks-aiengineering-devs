## Local default start with RAG — 2026-11-29

From the repository root,with the existing private .env:

```sh
podman compose up -d
```

The local .env now sets RAG_ENABLED=true. Qdrant starts without an extra profile;
backend waits for its /readyz healthcheck. Application services use pull_policy:
build to include current code; COMPOSE_PARALLEL_LIMIT=1 prevents simultaneous
Next.js builds in the local2GB Podman VM. First build may take longer; layers
are cached. Templates retain RAG_ENABLED=false for unconfigured environments.

URLs: website http://localhost:3000,backoffice http://localhost:3001/next,
knowledge http://localhost:3001/next/knowledge,API http://localhost:8080/docs.
Existing development JWT is required for knowledge; admin/technology or
patientAccess responsibleArea only. BACKEND_URL=http://backend:8000 is internal.

Default project remains healthcore-inventory-validation and preserves its
mvp-postgres-data volume. Qdrant reuses the existing external indexed volume
healthcore-rag-validation_rag-qdrant-data (RAG_QDRANT_VOLUME_NAME override).
This prepared local host already contains the four-policy index. Missing external
volume,index or keys is an explicit preparation failure; startup does not index
or invent data. New environments require approved private configuration and
explicit indexing. Do not delete volumes or run concurrent native indexing while
VM readers are active. No temporary compose.env/network override is needed here.

This local startup is expressly authorized; it does not approve clinical use,
production,commits,push or PR. Current evidence:
[default-start](../../docs/specs/rag-knowledge-base/default-compose-start.md).

## Unified local Compose

`docker-compose.yaml` is the sole active configuration; no Next.js override is required. The default project is `healthcore-inventory-validation`, preserving its existing database volume. Website: http://localhost:3000; Next.js backoffice: http://localhost:3001/next; API: http://localhost:8080/docs. Nginx redirects the backoffice root to Next.js and preserves legacy `/index.html` and `/management/` routes. Both Next.js apps use the same internal API at `http://backend:8000`. Inventory is available at `/next/inventory`.

Ports are read from .env: API_PORT=8080, FRONTEND_PORT=3000, BACKOFFICE_PORT=3001. BACKEND_URL=http://backend:8000 is internal; BACKOFFICE_URL=http://localhost:3001/next is browser-facing. Restart from the repository root with:

```sh
podman compose -f docker-compose.yaml up --build -d
```

For a fresh instance, supply your own approved environment values; never copy secrets into documentation. Do not delete database volumes.

The existing volume is `healthcore-inventory-validation_mvp-postgres-data`; both project and volume names determine its identity. A different `-p` creates an independent stack and volume. Verify the intended volume before starting `db-init`. `BACKOFFICE_URL` must be the base `/next` URL, without a screen suffix. The `.yaml` filename and default Next.js integration are explicitly authorized exceptions to the preserved historical `.yml` guidance. Current validation: [report](../../docs/specs/monorepo-architecture-restoration/current-validation-report.md).

# HealthCore backoffice — progressive Next.js migration

## Educational knowledge

`/next/knowledge` submits an authenticated POST read to `/knowledge/query`.
Navigation is shown for admin, technology and responsibleArea in patientAccess;
the API authorizes every call. Loading/error/answer are separate, duplicate
submissions are blocked, retries are manual, and late responses are discarded.
Questions and answers stay in component memory and clear on disconnect/401/reload.
React renders responses as inert text; no provider, model or vector configuration
is exposed. Only educational policies, without personal or clinical patient data.
The proxy permits only this exact POST and sanitizes its upstream responses;
all business-write uncertainty guards remain intact. Source/measurement evidence:
[RAG](../../docs/specs/rag-knowledge-base/implementation-status.md).

Internal pre-MVP prototype for isolated synthetic development. The native applications in `operational-incidents/` and `management/` remain available. This implementation does not authorize a pilot or production use.

## Runtime and routes

Next.js 16.4.5, React 19.3.1, TypeScript strict, Node 24 and pnpm 10.18.3. Run commands from this directory:

```sh
pnpm install --frozen-lockfile
APP_ENVIRONMENT=test BACKEND_URL=http://127.0.0.1:8000 pnpm dev
pnpm types:check
pnpm typecheck
pnpm test
pnpm build
APP_ENVIRONMENT=test BACKEND_URL=http://127.0.0.1:8000 pnpm start
```

Open `http://127.0.0.1:3100/next`. `pnpm start` copies generated assets to the standalone output. Set `HOSTNAME` and `PORT` if needed. Build/dev disable Next vendor telemetry. Business telemetry is separately opt-in (`TELEMETRY_ENABLED=false` by default).

| Route after `/next` | Behavior |
| --- | --- |
| `/management/catalogs`, `/management/reference-data`, `/management/audit` | Existing read-only Management queries |
| `/summary`, `/incidents`, `/incidents/new`, `/incidents/[id]` | Metrics, URL filters/paging, creation, editing, audited state/area changes and partial timeline |
| `/inventory` | Partial first-page dashboard; no global totals |
| `/inventory/items`, `/inventory/items/[id]` | NEW UI: catalog, lots, clinical stock/history and authorized actions |
| `/inventory/stock`, `/inventory/reorder`, `/inventory/audit` | NEW UI: scoped stock, reorder, audit and access denials |

## Authorization and data

Paste an existing synthetic development JWT. Its input clears after connection; credentials and remote state remain in memory and clear on disconnect/401/reload. Decoded claims only control presentation; the Python API validates signatures and scopes. The proxy has a fixed server-only `BACKEND_URL`, reviewed OpenAPI allowlist, bounded bodies, no cookies and private/no-store responses. It rejects use unless `APP_ENVIRONMENT=development` or `test`. The auth-token endpoint is not exposed through this proxy.

Incident permissions remain admin/technology/responsibleArea/compliance/direction. Direction sees summaries only; responsibleArea edits title/description in its own area. Only admin reassigns areas. Inventory roles are independent: inventoryAdmin writes catalog/lots without stock; operator records in/out in its clinics; manager additionally configures reorder, counts and compensates; regional reads its jurisdictions; auditor reads stock/audit within authorized historical country scope. No UI action grants backend permission.

Inventory clinical roles select assigned clinic UUIDs; regional/history queries retain API-validated UUID input. Lots are selected by code from the paged item lot list. The current API offers no nominal clinic lookup to these roles, no configuration GET and no list totals. Next-page remains available on short array pages. Stock is calculated by the API. Writes never retry automatically or optimistically; uncertain results require consulting authoritative data/history and explicit acknowledgement. No drafts or patient data are persisted in browser storage. Use synthetic operational text only.

## Local coexistence and rollback preparation

The default stack now includes Next.js; legacy application files are preserved. `../../docker-compose.yaml` includes the private Next.js service and Nginx proxy by default. Open http://localhost:3001/next; the root redirects there. No override is required. Review configuration with fictional variables and `--env-file /dev/null`; the stack must only be used with an isolated synthetic backend. Running or deploying a shared stack requires separate authorization.

The Nginx map redirects `/` to `/next` and preserves `/index.html` and `/management/`, forwards `/next` and `/next/`, and aliases `/api-core/` to the fixed reviewed forwarding handler. Existing telemetry receiver paths remain intact. The public frontend and its React history stay in `/uis/website`; the shell links to its local existing route and requires reconnection when switching applications.

Rollback is a UI-route change: restore the original Nginx template and disable the Next.js service using the same API/schema. Never delete database volumes or downgrade migrations. Inventory has no previous UI; disable its new routes rather than claiming a legacy fallback. Activation, retirement, production authentication, Compliance/Data Governance review and performance budgets remain separate gates.

## Reproducible synthetic validation

`scripts/validation-api.py` uses the backend test virtualenv, `pgserver`, a fresh temporary PostgreSQL database, synthetic seeds and a random process-only JWT key; it applies existing migrations only to that isolated database and serves port 18190. It never reads `.env`. Ctrl-C stops it. Install that test tooling in a temporary Python environment if unavailable; do not point the suite at shared data.

Build/start Next against that fixture API on a loopback port, then run with system Chrome installed:

```sh
HC_SYNTHETIC_TESTS=1 BACKOFFICE_TEST_URL=http://127.0.0.1:3100 BACKOFFICE_TEST_API=http://127.0.0.1:18190 pnpm test:e2e
node --test operational-incidents/telemetry/tests/*.test.mjs
```

The suite rejects non-loopback targets and requires the synthetic opt-in. It exercises real API permissions, scoped denials, immutable correction, memory-only connection, uncertain writes and automated accessibility at 320/393/1350 pixels. Traces, video and screenshots are disabled to avoid credential artifacts. Unit tests separately cover contract/error handling, cancellation, HTML escaping and mutation gates.

`contracts/openapi.json` is the reviewed backend-generated snapshot; `pnpm types:generate` regenerates transport types and `types:check` verifies drift against that snapshot. Refreshing the snapshot requires review against the actual backend (the check does not query a live API). No backend endpoint or schema changed here.

`scripts/validation-legacy.py` serves legacy assets read-only on loopback 8080. `HC_SYNTHETIC_TESTS=1 node scripts/measure.mjs` compares Management cold/warm in three trials at two widths against the same API, emitting only metrics. Its scope and compression limitations are explicit; it is not a complete production benchmark. Execution evidence and remaining gates live in `../../memory-bank/specs/migrationBackoffice/nextjs-migration/`.

The API fixture defaults to 127.0.0.1. For an isolated Podman machine test only, `HC_QA_API_HOST=0.0.0.0` allows the temporary container to reach it; never use this harness on a shared environment.

`python scripts/validation-regression.py` (with temporary QA Python/pgserver available) runs the existing selected auth/incident/inventory/Management tests against a second fresh database, then stops PostgreSQL. It does not replace the E2E suite.

## Inventory UI SDD execution

`/next/inventory` shows partial first-page counts. Catalog search/state and stock priority/grouping operate only on the received page. Read timestamps show local receipt time and UTC reference, not a server snapshot timestamp. Entries/exits, counts and reorder configuration confirm the active context; pack conversion and count differences are previews only. Corrections require an original selected from loaded history, never an arbitrary movement UUID.

An uncertain write blocks all Inventory forms within the current in-memory session, including after navigation. Explicit acknowledgement permits reviewing a new intention; it does not prove that the original write failed. Disconnect/reload clears memory but does not reverse a write. No idempotency, exact reconciliation, new backend endpoint, browser storage, production identity or automatic audit disposal is added.

Validation and remaining manual accessibility gates are recorded in `../../memory-bank/specs/inventory-manager-ui/plan.md`. Tests use only the isolated synthetic API harness. Linux container dependencies require running Vitest/build in the matching container; native macOS Chrome runs E2E against the temporary loopback servers. No lint script is configured.

Inventory active field and secondary-button borders use the existing muted token for at least 3:1 contrast against white. Accessible structure, 320px reflow and CSS 200% enlargement have been checked; actual screen-reader and browser zoom review remain pending.


## Inventory UI-flow telemetry — 2026-11-02

Synthetic UI-flow telemetry adds POST /telemetry/inventory-flow with a closed request (action, clinicId, itemId, optional direction/flowToken). Selection requires stock:read; start requires movement:write and clinic-item configuration. Both revalidate active resources and actor scope. The server issues a regional HMAC flowId and signed credential bound to actor/clinic/item/direction, expiring within 300s and Bearer lifetime without extension. Declared UI gestures use the internal queue; POST /telemetry/events still rejects these types. The credential is not a stock operation or evidence that a human clicked. No persistence or durable dedup. Next captures trusted stock-link clicks and first movement-field interaction using bounded session memory, without delaying business actions. See [UI-flow lot](../../docs/specs/telemetry-event-capture/inventory-ui-flow-producers.md).


## Inventory flow abandonment — 2026-11-03

order_abandoned follows persisted UI selection/start flows. Authenticated activity and confirmation update stages without extending the300s credential; an internal processor scans up to100 rows every60s and closes open flows with≥30min of server-observed inactivity. An in/out movement may supply X-Inventory-Flow-Id: only the exact actor/item/clinic/direction/country binding becomes completed; other matching open flows become uncertain and emit no abandonment. Savepoints and a conservative fallback isolate ordinary tracking failures from business writes. No quantities, reasons, tokens or form contents in the table/events. Migration0013 creates only inventory_telemetry_flow. Retention/disposition and Compliance review remain pending; durable state does not imply durable delivery. See docs/specs/telemetry-event-capture/inventory-abandonment-producer.md for limits and evidence.


## Bounded telemetry closure — 2026-11-03

The current contract is 1.3.0 (39 types, 14 nullable). Clinic-explicit inventory audit reads now emit server-only `audit_accessed` with `surface=inventory` after a completed 2xx response. Active clinic/country, auditor scope and comparable historical country are independently revalidated; unknown/mixed history is discarded without changing the business response. API and consumers must use 1.3.0 together; 1.2.0 is rejected. The approved synthetic scope is technically validated, with 31 types partially instrumented and 8 without producers. Full coverage, durable delivery/retention and Compliance review remain pending. See `docs/specs/telemetry-event-capture/inventory-audit-and-close.md`; earlier version/coverage notes are historical.

## RAG evidence and source uncertainty — 2026-11-29

[Design](../../docs/rag/rag-design.md) and [human review](../../docs/specs/rag-knowledge-base/human-answer-review.md)
record the two expected gaps: Documento A is unidentified; exactly24h is not
covered by the less/more-than24h rules. Show the generated uncertainty as text;
never invent charges or a document identity. Questions are512characters max;
provider configuration and vector keys remain server-only. Server budget9s,
proxy10s,browser15s; no automatic retry. RAG is opt-in educational configuration,
not enabled by a navigation link. Final human sign-off remains pending.

## Next general telemetry receiver

The Next config returns the root-relative `/telemetry/events` receiver. The existing runtime resolves this path against the browser origin before connecting, so internal Next hostnames and reverse-proxy ports are not exposed as the delivery origin. Absolute legacy receiver configuration remains supported. The authenticated context, contract 1.3.0, opt-in gate and received-only ACK remain unchanged. Validate with the telemetry Node tests and `pnpm test`, `pnpm types:check`, `pnpm typecheck`; verify general Next navigation in an isolated synthetic E2E before activation.


## Telemetry batch accounting — authorized HTTP increment

POST /telemetry/events now returns HTTP200 with exactly received, stored and rejected after commit. Counts are nonnegative integers and received=stored+rejected. Invalid elements are rejected individually; storage failures remain503. The existing event contract, PostgreSQL table and internal queue receipts are unchanged.

The shared browser client accepts the legacy received-only ACK and the new three-field ACK during rollout, checks exact keys/totals and finalizes a processed mixed batch without retrying stored events. Update/reload clients before activating the backend contract. The reviewed OpenAPI response and generated types are updated; the original event models/schemaVersion remain unchanged. This explicitly authorized frontend adaptation supersedes the earlier no-frontend-change restriction for this increment only.

## Supply telemetry fields

Inventory forms include product category/expiry, lot expiry, inbound exact cost
per base unit/currency/vendor UUID, and outbound department. New UI purchases
require cost and currency; new consumptions require general_consultation or
chronic_care. API still accepts legacy omissions, which remain explicit NULL and
cannot prove complete business reporting. The backend owns historical snapshots,
regional authorization and five canonical server events1.4.0; browser service1.3.0
remains unchanged. No editable stock or patient fields are introduced. Report
GET /telemetry/report is authorized through the current API proxy for technical
roles in synthetic environments; no business dashboard or ETL is implemented.

Security dependency update approved on 2026-12-17: Next16.4.5, explicit Vite8.3.7 development peer, ws8.23.3 and semver7.8.6 in the frozen lockfile. Validation uses clean temporary installations; existing workspace modules may remain older until reinstalled. See ../../docs/specs/telemetry-remediation/security-review.md.

## Monthly supply reporting

`/next/reporting` displays the four Monthly Clinic Supply Performance Report KPIs
from the existing reporting service. Direction and compliance see its navigation
link; backend authorization also requires both US and UK jurisdiction scopes.
Costs remain separate in USD and GBP. The response month is visible and optional
month selection reads an existing publication; the page never triggers ETL.

The proxy enables only GET `/reporting/monthly-clinic-supply-performance` with
optional `month_start`. It preserves the signed bearer, fixed upstream and private
no-store response. Loading, no publication, incomplete/unavailable, invalid response
and permission errors remain distinct; zero is displayed only when returned by the
published report. Existing sessions and abort handling discard stale responses.

Validation uses a temporary installation of the frozen lockfile, leaving workspace
modules untouched. `pnpm test`, `pnpm typecheck`, `pnpm types:check` and `pnpm build`
apply. `tests/e2e/reporting.spec.ts` additionally requires the existing synthetic
loopback E2E environment and `HC_REPORTING_QA_FILE`, a private temporary fixture
containing test tokens and expected persisted data. `HC_REPORTING_SCREENSHOT`
optionally selects the output screenshot path. Never commit that token fixture.
See `../../data/pipelines/PIPELINE_PRODUCTION_REPORT.md` for executed evidence.
