# Propuesta local para actualizar el PR #2

PR existente y fusionado: [#2](https://github.com/4GeeksAcademy/mrzarkas-4geeks-aiengineering-devs/pull/2). No se ha modificado. Esta propuesta se refiere al ejercicio histórico `5b7f17b→42b7344`; los documentos de reconciliación y el incremento Next actual no forman parte de esos commits. Los enlaces a archivos todavía locales sólo estarán disponibles remotamente cuando se autorice y complete su publicación; no se afirma que el PR ya los contiene.

Título propuesto: **feat: telemetry event storage**

---

The telemetry receiver and existing internal sinks now persist valid events through one PostgreSQL bulk INSERT and one transaction per batch. Invalid elements are rejected individually; database failures roll back and return a safe failure instead of a success receipt.

Alembic0014 creates telemetry_events with the eight required columns, three query indexes and no update/delete application API. Mapping preserves the contract1.3.0 allowlists and HealthCore dimensions. The mapping and metadata policy are documented in [telemetry-plan](../../telemetry/telemetry-plan.md) and [mapping allowlist](mapping-allowlist.md).

## Approved adaptations

- PostgreSQL replaces Supabase with the project owner's authorization.
- TelemetryEvent remains the original discriminated union. A reusable TypeAdapter validates each raw event because this union has no model_validate method.
- HTTP200 keeps exactly `{received:N}`: the existing TelemetryService validates the JSON body and rejects additional keys. Stored/rejected are calculated after commit and verified separately through internal results, safe logs and SQL. This is an explicit deviation from the exercise's three-field response, not literal compliance. Owner ratification is recorded in [delivery reconciliation](delivery-reconciliation-2026-12-15.md); evaluator acceptance has not been evidenced.

## Persistence evidence

Existing PostgreSQL screenshots below show the schema/indexes and more than five actual synthetic rows, including technical events and the business event incident_transitioned. They are historical captures, not a fresh database snapshot.

![PostgreSQL telemetry schema and rows](../../../evidencias/telemetry_table.png)

![PostgreSQL events including a business transition](../../../evidencias/telemetry_events.png)

Inventory entry and exit were generated through the backoffice in isolated Chrome E2E, returned HTTP201/201 and persisted inbound_order_completed/outbound_order_completed. An independent SQL connection verified both movements and balance4, plus technical session/navigation events. See [E2E evidence](e2e-result.json) and [revalidation](revalidation-results-2026-12-15.json). These rows belong to the isolated E2E database; they are not claimed as rows in the habitual development database.

## Mixed batch: actual HTTP response

The recorded synthetic local activation sent seven events: five valid and two invalid. The endpoint returned HTTP200 with this actual body:

```json
{"received":7}
```

Separate verification, not the HTTP body: stored=5 and rejected=2, recorded in [local activation](local-activation.json). The five recorded eventIds remain queryable in the current PostgreSQL read-only evidence. See the [evidence package](delivery-evidence-2026-12-15.json). Do not present a synthetic `{received,stored,rejected}` object as a server response.

## Frontend and validation

**Telemetry Event Storage changed no frontend lines.** Both `git diff 5b7f17b 42b7344 -- uis` and `git diff 42b7344 3208eaa -- uis` are empty; the original Pydantic models and three event contracts are unchanged. The authorized Next origin fix on15December is a separate subsequent increment, not part of the historical storage PR.

849 backend tests passed with zero failures/errors/skips, including90storage cases. The historical PR validation used75Node telemetry and73Next tests with type checks. The subsequent origin fix used78Node/78Next tests and build/type checks; those counts are not attributed to the historical PR. SQL integration verifies single multirow INSERT, commit/rollback, JSONB, indexes and partial batches.

## Limits

Queues remain best effort; lost responses can duplicate rows. Application immutability does not mean the runtime database owner lacks UPDATE/DELETE privileges. No deduplication, outbox, purge, new provider or production/clinical approval is introduced. The historical Next general-origin limitation was fixed in a later authorized increment. This submission requires evaluator acceptance of the documented deviations.

---

## Publicación pendiente

Revisar esta descripción y su evidencia antes de autorizar cambios remotos. Commit/push de documentos locales y edición del PR histórico son operaciones distintas; la continuación actual sólo prepara el material. No se crea un nuevo PR ni se modifica una rama histórica.
