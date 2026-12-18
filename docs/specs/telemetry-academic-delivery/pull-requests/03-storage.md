Academic delivery of the four telemetry exercises, based on the existing monorepo.
This PR is one stage of a sequential delivery. Earlier stages may appear in its
main comparison until they are merged; the exercise-specific commit is identified
in the delivery manifest. No automatic merge or academic approval is claimed.

This stage provides the storage proof and repeatable SQL verification. Existing
storage delivery PRs2 and3 are already merged; capture remediation adds stable
identity/receipt metadata in auxiliary tables without changing telemetry_events'
eight columns or its three secondary indexes. PostgreSQL substitutes Supabase by
explicit project decision. It remains a per-item, single-bulk-insert endpoint with
received/stored/rejected; replay is idempotent and conflicting content rejected.

See evidence/telemetry-rows.json and its rendered SQL figure: at least5actual stored rows,
including technical and business types. Mixed batch response is in live-results.json.
The storage evidence commit makes no frontend changes relative to the capture
stage. Do not interpret a cumulative comparison with main as that claim.

Previous PRs:
- https://github.com/4GeeksAcademy/mrzarkas-4geeks-aiengineering-devs/pull/2
- https://github.com/4GeeksAcademy/mrzarkas-4geeks-aiengineering-devs/pull/3
