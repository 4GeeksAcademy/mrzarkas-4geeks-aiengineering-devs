# Academic equivalences and limits

The course sources remain unchanged. Project approval is not academic grading.

| Original requirement | Delivered equivalent | Reason / evidence |
|---|---|---|
| Supabase | PostgreSQL16, same eight-column telemetry_events table and three secondary indexes | Explicit architectural authorization; real SQL/HTTP evidence and migrations |
| services/telemetry/analysis.py | services/central-api/app/telemetry/analysis.py | Existing centralized FastAPI packaging; same three pure metrics/SQL/Pandas contract |
| One event model / model_validate per item | Existing1.3 models and TypeAdapter;1.4 server-only canonical supply contracts | Preserve historical browser contract; strict per-item validation and batch partial acceptance; documented owner authorization |
| Browser captures inventory events | Authoritative server supply facts plus browser instrumentation | No browser assertions about cost/stock/patient data; actual UI operations drive persisted facts |
| visibilitychange/sendBeacon | Authenticated transport through the existing service | Existing Bearer/context policy preserved; beacon cannot add these headers; transport equivalence explicitly documented |
| Stub receipt only | Current real endpoint supersedes the earlier stub | Storage already merged in PR2/3; current200response carries received/stored/rejected. No fabricated historical stub capture |
| Frontend unchanged during storage replacement | No frontend changes in the storage evidence commit relative to capture stage | Shared staged history is disclosed; capture changes belong to preceding stage, never claim unchanged compared to entire main |

Optional: auth-failure metric and technical dashboard are not implemented. Web
Vitals/authentication capture remains partial where documented. They are identified
as optional; not silently counted as mandatory successes. General report is
technical volume/errors/latency, never monthly business KPIs. No real patient data.

## Visual evidence equivalence requiring academic review

Native Chrome/DevTools control was unavailable (browser host unavailable and native
control returned expired continuation twice). No manual DevTools screenshot is
fabricated. browser-network.json records actual Chrome request/response counts and
status; network-evidence.png renders that trace. telemetry-rows.json is an actual
PostgreSQL query; telemetry-rows.png renders those exact five rows. The unmodified
full JSON accompanies the figures. backoffice-after-capture.png is a real automated
browser screenshot after disconnecting, without credentials. Reviewer acceptance
of these visual equivalents remains pending; the PR explicitly discloses it.
