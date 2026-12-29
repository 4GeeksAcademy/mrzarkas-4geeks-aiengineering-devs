# T14 — Renovación y recuperación del worker sintético

Autorización: «continua» después de explicar T14. Alcance local de la Parte 2:
`app/reporting/jobs.py`, un módulo interno de renovación, pruebas aisladas y
documentación bilingüe. No se cambian contratos HTTP, KPI, fuentes, migraciones,
credenciales, infraestructura, Rules ni Memory Bank. Sin commit/push.

## Criterios de aceptación

- L01: renovar la reserva vigente cada 30 segundos usando reloj PostgreSQL y CAS
  por UUID/token/estado, con timeout de renovación de 10 segundos. Nunca renovar una reserva expirada o de otro worker.
- L02: una ejecución activa conserva su exclusión después del plazo original.
- L03: pérdida de reserva o fallo de renovación cancela el trabajo local y no
  permite confirmar éxito mediante el resultado del executor.
- L04: cancelar el dispatcher detiene su trabajo y renovación; libera sólo su
  reserva vigente. Sin publicación confirmada vuelve a Pending y puede recuperar
  checkpoints con el mismo UUID; al agotar tres intentos queda Failed y libera
  la ventana; con marker confirmado conserva Completed.
- L05: errores/estado no contienen payload, SQL, actor, credenciales ni PHI.
- L06: reintentos y replay existentes siguen funcionando. El calendario 2027 se
  conserva; años sin referencias ratificadas se rechazan, sin SLA corporativo.

La reserva renovada es liveness interno, no auditoría ni un nuevo campo público.
La cancelación cooperativa no garantiza detener un proceso remoto ni una llamada
bloqueante que ignore cancelación. El fencing de publicación existente conserva
su responsabilidad. T16 debe mapear la aceptación global; no se declara T14 entero
cerrado mediante este incremento.
