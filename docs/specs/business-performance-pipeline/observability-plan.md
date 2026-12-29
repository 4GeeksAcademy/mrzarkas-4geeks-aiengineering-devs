# T14 — Correlación durable y diagnóstico sintético

Autorización: «continua» tras explicar la correlación/observabilidad pendiente.
Alcance: nueva migración 0025, modelo/módulo interno reporting, wrapper del flow,
pruebas aisladas y README/SDD. No modifica API, KPI, fuentes, migraciones anteriores,
auth, infraestructura, secretos, Rules o Memory Bank. Sin commit/push ni migración
compartida. Usa sólo datos sintéticos y el runtime local Prefect ya autorizado.

## Criterios

- O01: cada ejecución real Prefect se vincula por su UUID al run de negocio,
  conservando ejecuciones anteriores y sin duplicar el mismo UUID externo.
- O02: estados Running/Completed/Incomplete/Failed/Cancelled, tiempos y códigos
  categóricos durables, sin errores libres, payload/actor/token/paciente.
- O03: consulta interna exige entorno/país; recupera fase y conteos de checkpoints
  verificados y marker, con versiones/hashes y timestamp durable de heartbeat del
  worker en la solicitud existente. Completed requiere publicación, no estado Prefect/metadata.
- O04: replay, gap, reintento, cancelación y pérdida de reserva conservan el
  comportamiento previo; diagnóstico muestra lease vigente/caducado sin confundir
  liveness del worker con cobertura de fuentes.
- O05: migración nueva fresh/repeated/empty downgrade-upgrade y downgrade poblado
  rechazado. Sin cambio de las migraciones 0019–0024 ni origen de datos.
- O06: suite completa sin fallos/skips y revisión del diff. T16 sigue siendo la
  aceptación global de los doce escenarios; no se promete producción ni SLA.

Los registros son metadata operativa, no auditoría legal. La consulta se invoca
desde el límite de operador local, sin ruta HTTP ni concesión de permisos nueva.
Si la DB no está disponible, un registro puede quedar Running; el diagnóstico
usa la reserva y el marker, sin inventar una transición al caer un proceso.
Calendario ratificado 2027 conservado; Cloud/deployments/alertas compartidas fuera
de alcance. No se define retención operativa de producción en este incremento.
