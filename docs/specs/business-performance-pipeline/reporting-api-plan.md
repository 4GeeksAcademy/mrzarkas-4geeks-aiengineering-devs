# Incremento autorizado — API reporting y ejecución manual

2026-12-17. «continua» al paso propuesto de endpoints, estado y ejecución manual.
Implementar tres rutas normativas + polling en API central existente, política
local según matriz sintética ratificada y claims jurisdiction_ids existentes.
No modificar emisión/verificación JWT ni capacidades de otros módulos, CI/env/
infra/dependencias. El alcance aplica la matriz sólo a estas rutas; no otorga
permisos globales ni aprueba uso real.

Read board pack: scopeUS+UK obligatorio, un snapshot READ ONLY REPEATABLE READ para
ambos países/mismo mes; default último mes común completo. DTO exacto del briefing,
Decimal como token JSON numérico sin float.401/403/404/422/503, no-store, sin datos
de fuente/paciente/actor. GET no ejecuta ETL.

POST manual: body cerrado month_start/month_end/country/mode, header Idempotency-Key;
202/Location sólo tras registrar solicitud durable. Replay mismos actor/key/params
recupera receipt; parámetros distintos409. Ámbito regional firmado requerido.
Status/poll muestra sólo países autorizados, UUID ajeno404, status derivado de
confirmación durable, no RAM. Validación sanitaria segura sin echo de input.

Nueva0023 registra solicitudes y controles sintéticos de cierre exclusivamente
server-side (operador interno/tests, sin ruta HTTP de escritura). Sin control no
inferir cobertura: worker produce Incomplete. Worker durable local recupera Pending/
Running expirado con SKIP LOCKED/token, retries acotados y checkpoints ya existentes.
Lifespan inicia sólo development/test; POST no espera ETL. No Prefect/schedules.
Manual/backfill de un mes; multimes rechazado hasta su alcance propio. Backfill
admin requiere evidencia de control manual registrada, no acepta digest/clock desdeHTTP.
Calendario deprototipo2027: POSTusaUTCreal; testsinmutan sólo relojserverQA explícito.

Criterios: contrato/Decimal/default último común; auth/scope/filtros y sanitización;
202/idempotencia/409/estado/poll; ejecución real concontrol registrado hastaCompleted
y ausenciasIncomplete; recuperación/retries/falloACK sin duplicar; imports/APIcentral,
regresión/migraciones/protegidos intactos. Sin PHI, despliegue o commit automático.
