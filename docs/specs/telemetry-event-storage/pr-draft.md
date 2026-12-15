# Estado del borrador histórico — actualización2026-12-15

El contenido inferior conserva el borrador anterior a publicación. El PR#2 correspondiente sí fue creado yfusionado el14dediciembre. La [propuesta actual](pr-update-proposal-2026-12-15.md) prepara su título/material sinmodificarlo; la [reconciliación](delivery-reconciliation-2026-12-15.md) distingue ratificaciónactual,frontendposterior ydesviaciones. Lasreferenciasinferiores aorigengeneralNextpendiente correspondenalafaseanterioralparcheautorizado.

---

# PR draft — persist telemetry batches in local PostgreSQL

Target: `main`. Source: `feature/telemetryEventStorage`.
Baseline: `5b7f17b90b9437cb40fa9ac2a5d1cc8f087952d1`.
Status: prepared locally; not created or published. No commit/push is authorized
by this draft. Merge requires explicit human approval.

The existing telemetry receiver and internal sinks previously acknowledged
events without retaining them. Valid events now use one PostgreSQL multi-row
INSERT and one transaction per batch. Invalid elements are rejected individually;
database errors rollback and return a safe failure instead of a success receipt.

Alembic0014 adds telemetry_events with the required UUID/TIMESTAMPTZ/NUMERIC/JSONB
columns,CHECK and three indexes. A separate mapper allowlists contract1.3.0
properties and omits user/session identity. Existing pool,models,frontend,
capture triggers,URL and HTTP200 `{received:N}` remain intact. The developer
approved TypeAdapter validation and internal stored/rejected counts in place of
the two incompatible literal academic requirements; PostgreSQL substitutes the
Supabase provider requirement under the supplied architectural decision.

Validation:849 backend tests with PostgreSQL 16 isolated and no skips;75 telemetry
Node tests;73 existing Next tests plus type/contract checks. Chrome confirmed a
synthetic inventory entry/exit and legacy session/navigation200; an independent
DB connection confirmed four stored events and business balance4. Fresh/upgrade,
empty isolated migration roundtrip,bulk SQL,rollback,JSONB/indices,duplicate
policy and a QA INSERT-only role were verified.140 frontend/model/contract hashes
remain unchanged. [Evidence](implementation-status.md).

Limitations: queues remain best effort, lost responses may duplicate records,
and no dedup/purge is added. The existing Next telemetry config advertises an
internal0.0.0.0:3100 receiver in the tested proxy topology; general technical
capture was verified in legacy instead. Real runtime privileges,retention,
privacy/jurisdiction review and production remain separate gates. Initial tests used isolated stacks only. A subsequent explicit authorization activated the same implementation on the existing local synthetic database,with private recovery dump and preserved business counts/services; [local activation](local-activation.md). No real patient data or Compliance approval is claimed.
