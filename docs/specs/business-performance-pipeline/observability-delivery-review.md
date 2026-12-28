# Revisión de entrega — T14 sintético

## 1. Task

«Continua» después de explicar correlación/observabilidad. Criterios O01–O06 en
[observability-plan.md](observability-plan.md). Completar T14 para el runtime
sintético autorizado, sin ampliar calendario, API, indicadores o despliegue.

## 2. Change reference

`feature/business-performance-pipeline-design`, HEAD `b5d0fd3`. Código local sin
commit/push. No se aplicó ninguna migración al entorno compartido.

## 3. Files inspected

Contexto obligatorio, Memory Bank/convenciones, Rules 01–05/07–09, README raíz,
services/API/reporting y skill validate-delivery. Código completo de modelos,
orchestration, jobs, liveness, nuevo observability/0025; contratos de snapshot,
output y publication; pruebas Prefect, diagnóstico y cancelación; XML y Git.

Cambios preexistentes: models/orchestration/jobs/liveness, test_business_orchestration,
README bilingües, diseño y spec/tasks/plan/implementation-readiness. Nuevos:
0025_pipeline_executions.py, observability.py, test_business_observability.py,
plan/revisión/checks y tres XML. Los demás archivos preexistentes se preservan.

## 4. Acceptance matrix

| Criterio | Estado | Método / evidencia |
|---|---|---|
| O01 correlación durable | PASS | Prefect real: UUID registrado coincide con flow_run_id; replay conserva dos ejecuciones y generación; UUID externo repetido no duplica ni puede asociarse a otro run |
| O02 estados/tiempos seguros | PASS | Completed/Incomplete/Cancelled reales; errores categóricos restringidos; sin mensajes libres, actores, tokens o payload |
| O03 diagnóstico | PASS | Fases Requested/Extracted/Transformed/Completed; conteos/versiones/hashes verificados; otro entorno/país devuelve None; falso Completed queda Unconfirmed |
| O04 recuperación/liveness | PASS | Reinicio conserva diagnóstico; renovación persiste heartbeat; expiración no lo modifica; cancelación Prefect real conserva correlación y cero publicación |
| O05 migración | PASS | Fresh/repeated/empty roundtrip y seeds; downgrade poblado rechazado por ejecución o heartbeat; 0019–0024 intactas |
| O06 regresión | PASS | Suite final 1.014/0 fallos/0 errores/0 skips; AST/diff/identidad código y revisión de alcance |
| T14 tres tareas/contratos | PASS | Tres task runs reales completados; UUID-only y contratos existentes conservados |
| T14 checkpoints/reinicio/timeout | PASS | Checkpoints verificados, retry transitorio y cancelación; suite incluye pruebas previas de reserva/timeout/recovery |
| T14 Completed tras commit | PASS | Marker requerido en dispatcher/flow/diagnóstico; replay/ACK perdido y metadata falsa verificados |
| AC-01 contexto | PASS | Lecturas obligatorias y fuentes enumeradas |
| AC-02 negocio | PASS | Cuatro KPI/monedas/origen preservados; alcance sintético explícito |
| AC-03 arquitectura | PASS | API central y módulo reporting existentes; consulta interna sin ruta nueva |
| AC-04 Rules | PASS | Rules intactas, README bilingües y sin dependencias nuevas |
| AC-05 protección | PASS | Nueva migración acotada autorizada por continuación T14; anteriores/auth/env/infra/CI/Memory Bank/Rules intactos; sin migración compartida |
| AC-06 datos/secretos | PASS | Whitelist de salida, UUID y fixtures sintéticos; scan acotado de claves privadas/JWT sin hallazgos |
| AC-07 validación | PASS | XML completo final 1.014 y checks/hash; ninguna omisión |
| AC-08 aceptación | PASS | O01–O06 y criterio original T14 verificados para perfil 2027 local |
| AC-09 diff | PASS | Cambios acotados a metadata reporting/tests/SDD; archivos preexistentes ajenos preservados; staging vacío |
| AC-10 evidencia | PASS | XML, hashes de ocho archivos probados, estado Git y controles documentales |

## 5. Validation commands

Comandos reales sobre checkout desechable, con PostgreSQL tmpfs nuevo y sin .env
ni montajes de volúmenes existentes:

```sh
python3 /var/folders/gk/8kswhhq94555gy57xn_y2z680000gp/T/hc-bpp-observability-67it999p/validate.py observability
python3 /var/folders/gk/8kswhhq94555gy57xn_y2z680000gp/T/hc-bpp-observability-67it999p/validate.py full
git diff --check
```

- Enfocada inicial: PASS/exit 0, 21 pruebas en 30,24 s. Precede el timestamp
  heartbeat y las versiones finales; se conserva como evidencia de esa versión.
- Completa final: PASS/exit 0, **1.014 pruebas en 124,22 s**, cero fallos/errores/skips.
  Código del checkout probado idéntico a los ocho archivos finales del repositorio.
- Cinco casos en [observability-tests.xml](observability-tests.xml) extraídos de
  [observability-full-tests.xml](observability-full-tests.xml): no otra ejecución.
- Migraciones fresh/repeated/empty downgrade-upgrade, seeds y rechazo de downgrade
  poblado: PASS sólo en QA propia. Ambos contenedores propios se detuvieron.
- AST, scan acotado, diff --check, hashes, enlaces/fences, conservación de los
  24 requisitos y los criterios/dependencias de las 18 tareas: PASS.

El helper temporal adapta selección y evidencia de QA; no cambia los scripts
del repositorio ni instala servicios. [Checks](observability-checks.json).

## 6. Risks

Una caída de proceso/DB puede dejar una observación Running. El diagnóstico
expone reserva vigente/caducada y marker, sin inventar transiciones. Un marker
confirmado prevalece aunque una observación sea Failed/Cancelled. El registro
de ejecuciones no sustituye auditoría legal ni el cierre de cobertura de fuentes.
La cancelación sigue siendo cooperativa; no promete detener procesos remotos o
código bloqueante que ignore cancelación.

La consulta es interna al operador local; no concede permisos HTTP. Metadata
operativa sin PHI, sin política nueva de retención de producción. Calendario
ratificado sólo 2027; Cloud/deployment/SLA reales y gobernanza clínica pendientes.
No se autoriza piloto ni producción. T16/T17/Parte 3 no están cerrados.

## 7. Corrective recommendations

Continuar con T16: relacionar cada AC01–12 y escenario con evidencia exacta,
resolver las equivalencias pendientes y conservar la historia de pruebas. Después
revisar el candidato completo y Git en T17. No rehacer telemetría ni ampliar
calendario/infraestructura para el cierre académico por inferencia.

## 8. Final status

**PASS** para T14 implementado localmente en el perfil sintético autorizado.
No equivale a aceptación académica de toda la Parte 2 ni a una entrega en producción.
