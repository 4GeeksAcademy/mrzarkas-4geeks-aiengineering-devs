# Revisión de entrega — API reporting y despacho manual

## Tarea y referencia

2026-12-17. «continua» respondió al paso de endpoints reporting, consulta de estado
y ejecución manual. Alcance previo reporting-api-plan.md; revisión read-only con
validate-delivery. Expediente/evidencia SDD autorizado por el encargo original.
Rama `fix/telemetry-reconciliation-and-remediation`, base6328b4a, sin commits nuevos.

## Archivos inspeccionados

CONTEXT/AGENTS, Memory Bank obligatorio/conventions/índice y Rules01/02/03/05/07/08/
09/validate-delivery; README raíz/services/API/reporting. Briefing/diseño de rutas/
matriz ratificada, Actor/JWT/roles existentes (jurisdiction_ids ya disponibles),
sesiones/modelos/publicación. Nuevos router/service/policies/schemas/jobs/clock/
privacy, extensión models y0023, integración main, tests completos y runner QA.
Diff staged vacío, unstaged/nuevos inspeccionados, lista exhaustiva en
telemetry-remediation/changed-files.json. Guard confirma auth/JWT global/fuentes/
telemetría técnica/previas/frontend/dependencias/briefing intactos.

## Matriz de criterios

| Criterio | Estado | Evidencia |
|---|---|---|
| Cuatro rutas/contrato | PASS | OpenAPI54operaciones; board DTO exacto, números Decimal HTTP con magnitud29dígitos y microprecisión sin float; archivo reporting-api-openapi.json |
| Scope/roles/privacidad | PASS | Matriz ratificada local, jurisdiction_ids firmados/activos; admin no reader, vacío/US-onlyboard/rolesinventario/filtroUKajeno deniegan; UUIDajeno404; inputs/logs sanitizados/no-store |
| GET/default/incompletitud | PASS | Último común completoUS/UK conun snapshot; mes posterior parcial503; GETstatus mantiene Pending/attempts0,sin ETL; internalpubvisible poll200 sólo ámbito autorizado |
| POSTdurable/idempotencia | PASS |202/Location tras commit,mismos actor/key/params mismoUUID; cambios/ventana activa409; carrera distinta key1aceptada; ACKperdido503 tras commit real y replay202 mismafila |
| Worker/recovery | PASS | Lifespan realASGI ejecuta registrycontrol ->extract/transform/publication/Completed; sincontrolIncomplete0loaded; Runningexpirado/exhaustiónFailed; markersconfirmados dominanestado |
| Periodos/backfill | PASS | Unmescompleto/UTCcerrado2027; fechas/rango/mesabierto inválidos422; backfilltech403,admin requiere controlmanualserver; replay no crea run tras expirar ventana |
| Regresión/arquitectura | PASS |976backend/0skips y16HTTP/worker, replay final1;0023fresh/repeat/emptyroundtrip; APIcentral sin dependencia/SSO/CI/env/grants globales alterados |

Controles son registros de operador/tests con esquema/digest validado, sin rutaHTTP
de escritura; clientes no pueden afirmar cobertura, cantidades ni reloj. Sin
control se conserva incompletitud, no se extrapolan ceros. Scope combinado exige
ambas jurisdicciones; no se suma USD/GBP. La matriz de diseño ratificada se aplica
exclusivamente a rutas reporting por esta continuación, no a permisos de otros módulos.

## Matriz validate-delivery

| ID | Estado | Evidencia |
|---|---|---|
| AC-01 | PASS | Lecturas obligatorias ordenadas y pertinentes de la sesión |
| AC-02 | PASS | Briefing de cuatro KPI/DTO y política sintética ratificada, sin PHI/monedas mezcladas |
| AC-03 | PASS | Nuevo router en app/reporting existente/APIcentral, sin apps/microservicio/import hacks |
| AC-04 | PASS | Rules intactas, README bilingües, uv/dependencias preservados |
| AC-05 | PASS | Continuación expresa deAPI/manual y aplicación local de matriz;0023/worker/registro internos;auth/JWT/globalCAP/env/CI/previas/MemoryBank/Rules sin cambios |
| AC-06 | PASS | No paciente/actor/rawevents/token en DTO; errores fijos y loggingdeplantilla; keys hash sin token/plainactor almacenados |
| AC-07 | PASS |976full49.26s y12focused4.81s; finalreplay1PASS1.70s tras ajuste de lookup antes devalidar nueva ventana; guard/AST/JSON/diffcheck |
| AC-08 | PASS | Matriz de siete criterios con evidencia realHTTPASGI/PostgreSQL |
| AC-09 | PASS | Diff sólo plan, preexistentes preservados; nuevoOpenAPI/54paths verificado, stagingvacío |
| AC-10 | PASS | XML,código,contrato y registro decontinuación; sin atribuir firma/producción aClaire |

## Comandos y resultados

- `run_validation.py <QA-vacío1> --reporting-api`: PASS,exit0,12tests/0skips4.81s.
- `run_validation.py <QA-vacío2> --full`: PASS,exit0,975tests/0skips49.17s.
- Añadido caso de ACK perdido del registro tras commit real.
- `run_validation.py <QA-vacío3> --full`: PASS,exit0,976tests/0skips49.26s,
  incluye16casos HTTP/worker; XML business-final-tests.xml.
- Ajuste final: lookup del recibo existente antes de validar la ventana de una
  ejecución nueva, para permitir replay histórico sin ejecutar otra vez.
  `--prepared --reporting-replay`: PASS,exit0,1test/0skips1.70s. Esta prueba posterior
  verifica el único cambio de servicio después del full; no se anuncia otro full.
-0023fresh/repeated/roundtripvacío:PASS; guard de código no elimina tablas pobladas.
- AST/JSON/refsOpenAPI, perfil aprobado/hashes originales y guard auth/previas/
  fuentes/uis/deps/briefing, `git diff --check`:PASS; stagingGit vacío.
- UI/build/audit no reejecutados, sin frontend/dependencias modificados. CORS/ingress
  existentes conservados; contratos UIcached no regenerados como una nueva feature.

No fallos de tests en este incremento. Tres contenedores tmpfs etiquetados se
detuvieron sin volúmenes compartidos. No se publican credenciales/URLs de conexión.

## Riesgos y siguiente paso

Sólo desarrollo/test sintético. Referencia2027, serverUTC sin clockHTTP: meses no
cerrados/no soportados rechazan; QA usa reloj explícito. Registro de controles no
integra aún fuente real de cobertura. Worker local recupera solicitudes manuales,
no es Prefect/programación mensual. Sin backfill multimes, cancelación/scheduler,
UIreporting, despliegue o grants de producción. Scope real/SSO/retención/escala y
revisiónreal deClaire siguen pendientes. El issuer existente es dev-only, no acceso
de producción validado. APIimplementada y probada, stackcompartido no actualizado.

Siguiente: orquestación/programación mensual y requisitos operativos con alcance
propio. No commits/push/PR/despliegue por esta revisión.

## Estado final

**PASS** deAPIreporting/ejecución manual del prototipo sintético. No equivale a
autorización de producción/piloto ni cierre de la gobernanza real.
