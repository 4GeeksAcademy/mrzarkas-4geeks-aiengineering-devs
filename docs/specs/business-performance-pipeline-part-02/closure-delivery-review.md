# Revisión de cierre — CLI manual UTC y evidencia E2E

## Task

Cerrar los tres puntos identificados después de f27e239: encabezados SDD, prueba única CLI→SQL→HTTP y ejecución del mes anterior real fuera de2027. La autorización posterior «hazlo» incluye el cambio interno concreto explicado al usuario; ver [autorización](closure-authorization.md). Revisión read-only mediante [validate-delivery](../../../.agents/skills/validate-delivery/SKILL.md); el informe se registra como documentación del alcance autorizado.

## Change reference

Rama feature/business-performance-pipeline-resilience, baseline f27e239. Los tres commits anteriores se conservan. El usuario autorizó crear los commits de cierre. El soporte de meses UTC y sus pruebas quedaron en3ed7728; este expediente se incorpora al segundo commit local. No hay push, PR, despliegue ni aplicación de migraciones a bases compartidas.

## Files inspected

Contexto obligatorio, Memory Bank/Rules aplicables, README de componentes, SPEC/PLAN/TASKS/RTM y fuentes normativas. Diff completo de source_closure, extracción, métricas, publicación y solicitudes; pruebas nuevas y código del comando instalado. Siete documentos SDD con60marcadores de encabezado corregidos sin cambiar contenido normativo; diseño y README bilingües ampliados. Inventario y hashes en [closure-reviewed-files.json](closure-reviewed-files.json), comprobaciones estáticas en [closure-static-checks.json](closure-static-checks.json).

La parada manual posterior queda verificada en [closure-cleanup-check.json](closure-cleanup-check.json). No se repitió la suite porque esta actualización sólo registra la resolución operativa.

El único módulo compartido de telemetría modificado es source_closure.py, con autorización específica. La tabla/events, análisis técnico, frontend, autenticación, migraciones, Memory Bank y Rules siguen intactos. La fórmula de los cuatro KPI conserva su lógica; metrics cambia únicamente la guardia de año.

## Acceptance matrix

| Criterio | Estado | Evidencia |
|---|---|---|
| Parada del entorno temporal | PASS |Usuario confirma parada manual; postmaster.pid ausente y último log de PostgreSQL indica apagado; closure-cleanup-check.json. |
| Encabezados correctos y contenido preservado | PASS |60marcadores en7documentos; comparación textual omitiendo sólo marcadores; enlaces y diff check. |
| Una única cadena CLI→SQL→HTTP | PASS |test_business_cli_sql_http_e2e: comando raíz sin flags para US/UK, sin checkpoints previos; SQL/HTTP de las mismas publicaciones y golden independiente. |
| Mes anterior del reloj real | PASS enfocado |Caso real_clock sin sustituir clock.now, noviembre2026, publicación válida y respuesta HTTP exacta. |
| Comportamiento por defecto de fuentes conservado | PASS enfocado |Política legacy2027por defecto; opt-in UTC2026/2028; desconocida/cobertura incompleta/mes abierto rechazados. |
| Fórmulas, monedas y contratos conservados | PASS |Cambio de guardia de año; golden21.25USD/GBP y counts1/1/1; OpenAPI idéntico47rutas/54operaciones. |
| AC-01 Contexto | PASS |Fuentes obligatorias leídas antes de implementar; Rules y convenciones pertinentes. |
| AC-02 Negocio | PASS |Mes UTC cerrado, cuatro KPI y cobertura confiable; ningún calendario empresarial inventado ni datos de pacientes. |
| AC-03 Arquitectura | PASS |Mismo paquete/dispatcher/API y validador reutilizado; sin duplicar extracción. |
| AC-04 Rules | PASS |Código en rutas existentes, uv y README bilingües; Rules/Memory Bank intactos. |
| AC-05 Protegidos | PASS |Autorización posterior del módulo compartido registrada;281archivos protegidos restantes iguales aHEAD. |
| AC-06 Secretos/PHI | PASS |Scan de contenido introducido y revisión de fixtures/XML; sólo suministros sintéticos, sin credenciales literales nuevas. |
| AC-07 Validaciones completas | PASS |closure-full-tests.xml:1086PASS/0fallos/0skips en403.22s; seis casos enfocados PASS. |
| AC-08 Tres puntos y regresión | PASS |Los tres puntos verificados y regresión completa1086PASS. |
| AC-09 Scope | PASS |Diff sólo de cierre autorizado; briefing preservado, con operaciones Git locales expresamente autorizadas. |
| AC-10 Evidencia | PASS |XML enfocado y completo, hashes, comparación OpenAPI, autorización y apagado manual verificado. |

## Validation commands

`python3 /private/tmp/hc_bpp2_closure_calendar.py --prepared`: PASS, exit0,6passed en48.88s; [closure-calendar-tests.xml](closure-calendar-tests.xml). Incluye E2E con2027QA y reloj real, snapshots2026/2028 y guardias de políticas/ventana/cobertura. La rueda normal se reconstruyó con bibliotecas existentes y se reinstaló únicamente healthcore-central-api, offline/no-deps; pyproject/uv.lock intactos.

`python3 /private/tmp/hc_bpp2_closure_full.py --prepared`: PASS, exit0,1086passed en403.22s; [closure-full-tests.xml](closure-full-tests.xml). La suite usa el cluster PostgreSQL16.2privado preparado y verificado en el paso anterior. Datos y credenciales permanecen fuera del repositorio; los helpers crean y limpian sus propias DB.

`git diff --check`, AST, comparación de contenido de encabezados, enlaces, briefing/copia oficial y scan de secretos introducidos: PASS. OpenAPI del checkout comparado con una extracción privada de HEAD: idéntico,47rutas/54operaciones; [closure-contract-checks.json](closure-contract-checks.json).

## Risks

La ampliación cubre ejecución manual mensual CLI/API. El scheduler de festivos y los adaptadores avanzados de revisión/backfill por lotes conservan su alcance anterior. No se infieren festivos de HealthCore ni se promete un SLA. La calidad/cobertura pendiente sigue produciendo Incomplete.

No se autoriza tratamiento real de PHI, piloto ni producción. La política UTC es interna y explícita; el validador compartido conserva2027por defecto y rechaza políticas desconocidas. Las identidades de extracción y verificación fresca utilizan la misma política, evitando publicación desde un snapshot distinto.

La revisión automática volvió a rechazar la parada exacta del cluster propio incluso reconociendo la autorización posterior. Su razón fue que la acción anteriormente bloqueada por content-filter no puede reintentarse y debe quedar pendiente de limpieza manual. No se usan vías alternativas ni se repite la acción. El usuario ejecutó posteriormente la parada manual y confirmó «hecho». La comprobación read-only detecta postmaster.pid ausente y el último log de PostgreSQL registra apagado; [closure-cleanup-check.json](closure-cleanup-check.json). El bloqueo operativo queda resuelto; servicios y bases compartidos no fueron modificados.

## Corrective recommendations

Ninguna corrección pendiente de este incremento. La regresión completa y su XML están verificados y el cluster propio está detenido por la ejecución manual del usuario. El usuario autorizó guardar los últimos cambios en dos commits locales: soporte manual/pruebas y expediente SDD/evidencias. No se autoriza push, PR ni despliegue.

## Final status

**PASS** para el cierre de los tres puntos del prototipo sintético: implementación y evidencias verificadas, suite completa1086PASS y parada manual del cluster confirmada por usuario y comprobación read-only. No quedan bloqueos de este incremento; no implica piloto/producción ni nuevos permisos de Git.
