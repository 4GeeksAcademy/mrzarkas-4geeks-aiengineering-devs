# Plan e implementation gate

Incremento0: fuentes/historial/baseline/SDD — terminado antes de código. Base existente justificada, fetch0/0, 849 pruebas PostgreSQL PASS. Implementación autorizada por encargo actual; planes históricos no imponen aprobación adicional del alcance ya autorizado. D01–05 no se inventan: tareas de negocio dependientes permanecen abiertas.
Incremento1: REUSE_EXISTING captura/sinks/modelos, sin cherry-pick (ninguna rama exclusiva).
Incremento2: ledger auxiliar y migración nueva, hash/proyección, concurrencia, received_at e históricos. No alterar0014 ni tabla original. Si conflicto histórico, no backfill fabricado ni eliminación.
Incremento3: análisis técnico en paquete existente + router/caché, uv/Pandas, sin reportes de negocio. Mantener auth existente, lectura general sintética; D05 para regional/real.
Incremento4: pruebas enfocadas PostgreSQL fresh/upgrade/rollback/carreras; golden independiente y HTTP, luego suite completa/backend y Node del transporte.
Incremento5: extender fuentes de negocio sólo tras decisiones D01–05 concretas; no crear eventos manuales para simular productores.
Incremento6: actualizar matrices, readiness y revisión validate-delivery. No declarar COMPLETED mientras falten fuentes obligatorias. Sin commit/publicación hasta gates pertinentes satisfechos.

```mermaid
flowchart LR
  P[Productores existentes] --> V[Validación estricta]
  V --> D[Reserva ledger y comparación]
  D --> S[INSERT único telemetry_events]
  S --> A[SQL filtrado y Pandas]
  A --> R[GET reporte técnico con TTL60]
  S -. lector futuro .-> B[Business Performance Pipeline pendiente]
```

Riesgos: pérdida best-effort anterior a commit sigue existente; eventId no reemplaza identidad de movimiento; NULL histórico de recepción; permisos regionales y fuentes de compra/caducidad pendientes. rollback de migración sólo base descartable vacía; downgrade en datos reales no autorizado.
