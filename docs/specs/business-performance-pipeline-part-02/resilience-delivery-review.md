# Revisión de entrega — remediación sintética autorizada

## Task

Cerrar las brechas de la Parte2 mediante remediación incremental y verificación de la implementación existente, preservando Parte3 y telemetría. El usuario ratificó lotes distintos y autorizó ambos cambios protegidos para el prototipo sintético: caché regional persistente y diagnósticos mediante nueva migración. [Registro de autorización](authorization-2026-12-30.md).

Este informe registra una revisión read-only mediante [validate-delivery](../../../.agents/skills/validate-delivery/SKILL.md). Su escritura como evidencia documental pertenece al alcance autorizado del expediente; la skill no ha implementado ni reparado código. Los informes anteriores se conservan como historia.

## Change reference

Rama main, baseline6e84af8. Los commits Parte1 y correcciones de telemetría están en sus ancestros. Sin staging, cambio de rama, commit, push, PR ni despliegue. La rama específica sigue siendo una propuesta para una futura operación autorizada; no se integró nada automáticamente.

## Files inspected

Contexto obligatorio en orden, índice y convenciones del Memory Bank, Rules01/07/09 y02/03/04/05/08, README de raíz/docs/pipelines/servicios y componentes afectados. El antiguo technology-stack se contrastó con el código actual, sin corregir documentos protegidos.

Se inspeccionaron el diff completo de archivos rastreados y los módulos/tests nuevos, no sólo git diff: entry point/CLI, identidad e integridad de caché, límites de lectura, clasificación de errores, ContextVars, aislamiento del worker, ejecución Prefect, extracción/transformación/publicación, dispatcher/metadata, modelo y nueva0026. Se revisaron las pruebas nuevas de cache/procesos/daños/CLI/default/cancelación/retries/esquema y los ajustes tipados de fixtures existentes. Las aserciones de Parte3 se conservan y las tasks adicionales tienen pruebas propias.

El inventario exhaustivo y hashes está en [reviewed-files.json](reviewed-files.json); la evidencia vigente en [final-verification.json](final-verification.json), [current-runtime-hashes.json](current-runtime-hashes.json) y los XML. El briefing no rastreado preexistente se incluye como preservado, no como modificación de esta entrega. El enunciado oficial coincide byte-a-byte con el adjunto.

## Acceptance matrix

| Criterio | Estado | Método y evidencia |
|---|---|---|
| Reutilizar funciones correctas y conservar Parte3 | PASS | Entry point delegado y compute callback; misma publicación/dispatcher/contratos; tests subflows/board pack y suite completa. |
| CLI obligatoria desde raíz | PASS para2027 | Rueda instalada, comando real y default BPP_COUNTRY, exit0sólo con marker; test_business_cli/defaults y smoke uvfrozen/no-sync. |
| Caché Prefect funcional y1hora | PASS | Clave completa, JSON+índice regional; nuevo UUID, tres procesos/servidores reales, expiración, contenido nuevo, corrupción y archivo ausente. |
| Task opcional con return_state=True | PASS | Inspección explícita; Failed registrado independientemente y negocio/CLICompleted; test_business_optional_evaluation. |
| Resolver caducidad antes de modificar | PASS | Usuario ratifica lotes distintos, metrics.py sin cambio; prueba duplicado canónico y rechazos incompatibles. |
| Reintentos selectivos y acotados | PASS | Permanente no retry, transitorio hasta3intentos/flow; hijo no multiplica presupuesto; dispatcher hasta3recuperaciones. |
| Bounds sin truncar | PASS | COUNT(limit+1) antes de materialización dentro del mismo RR/RO; prueba sin checkpoint parcial ni alteración de publicación previa. |
| Metadata durable independiente | PASS | Ejecuciones existentes y nueva0026; error/cache/origin; conteo de checkpoint tras fallo; cancelación real libera reserva después de terminar worker. |
| API responsiva y contratos intactos | PASS | Prefect fuera deASGI en loop/pool propio; HTTP real, roles, restart; OpenAPI igual47paths/54operations. |
| Preservar briefing/históricos/protegidos | PASS |281archivos contrastados contraHEAD sin diferencias; SHA briefing y copia oficial; sólo adiciones al diseño/expediente. |
| Generalizar calendario/default a otros años | PARTIALLY COMPLIANT / fuera del incremento | R06conservada;2026yotrosaños no soportados. No se atribuye conformidad de ejecución general. |
| AC-01 Contexto | PASS | Lecturas obligatorias/Rules/README realizadas antes de modificación; fuentes anteriores contrastadas con checkout. |
| AC-02 Negocio | PASS | Cuatro KPI aprobados, mesUTC, USD/GBP separados; lotes ratificados; sólo suministros sintéticos. |
| AC-03 Arquitectura | PASS | ETL en paquete data existente, HTTP en central-api; ninguna segunda aplicación ni traslado. |
| AC-04 Rules | PASS | uv/lock existente, estructura, README bilingües; Memory Bank y Rules sin cambios. |
| AC-05 Protegidos | PASS | Nueva persistencia/diagnóstico expresamente autorizados para QA; migraciones anteriores/auth/env/infra intactos; no aplicación compartida. |
| AC-06 Secretos/PHI | PASS del contenido introducido | Revisión de módulos/fixtures/XML y patrones de privatekey/AWS/DSN/JWT sin valores nuevos; contraseñas privadas fuera del repo. Dos coincidencias de patrón DSN en README ya existían enHEAD y no fueron introducidas. |
| AC-07 Validaciones | PASS | Suite vigente1079/0fallos/0skips, cancelación adicional1PASS, comprobaciones AST/hash/enlaces/diff; comandos en receta. |
| AC-08 Criterios del incremento | PASS |91EARS enlazados a pruebas/inspección;27cláusulas/19ítems reconciliados; límite2027explicitado en vez de ocultarlo. |
| AC-09 Scope | PASS | Inventario completo sólo paquete/entry point/tests/docs/modelo/nueva0026autorizados; briefing preservado, staging vacío. |
| AC-10 Evidencia | PASS | XML vigentes, hashes, OpenAPI, autorización y matriz porID; ejecuciones históricas distinguidas y limitaciones explícitas. |

## Validation commands

[Receta y comandos exactos](validation-recipe.md). La suite completa vigente terminó con **1079passed en302.00s**, exit0, sin fallos ni omisiones. La prueba adicional real de cancelación terminó con **1passed en7.68s**, exit0. Las37pruebas enfocadas del worker/API/incidencias también pasaron antes de la suite completa; no se suman otra vez como nuevos casos.

Se verificaron migraciones y seeds en cuatro DB de un cluster PostgreSQL16.2privado, después de `SHOW data_directory`. La nueva0026se aplicó sólo allí y en las DB nuevas de fixtures. La prueba de downgrade poblado conserva la fila diagnóstica. La rueda normal se construyó con bibliotecas ya cacheadas y se reinstaló sólo el paquete central-api existente, offline/no-deps; pyproject yuv.lock permanecen iguales.

OpenAPI se comparó con baseline: idéntico, SHA256 `9c31ed1680a9d4eefd89884ed3af19752ad6aaa7ce6b12707d4425e1190c11d3`. Hashes y diff de fuentes/telemetría/contratos/frontend son iguales aHEAD. La fórmula metrics.py está intacta. Comando raíz --help y variante uvfrozen/no-sync: exit0. AST de módulos nuevos/modificados y git diff --check: PASS.

El cluster PostgreSQL creado para esta validación quedó detenido con pg_ctl, exit0. No se eliminaron sus archivos ni se detuvieron servicios compartidos. La revisión final de enlaces confirmó91IDs únicos,27cláusulas y19ítems del checklist sin enlaces rotos.

Historia de validación conservada: resilience-full-tests.xml contiene1069PASS y1fallo de resolución de incidencia técnica; su reejecución aislada pasó. No se declaró aquella suite PASS. La revisión posterior completa pasó1077casos; tras aislar el arranque síncrono de Prefect del loopASGI, la suite vigente pasó1079casos. No se afirma una causa única probada del fallo intermitente ni se debilitaron pruebas de telemetría. El ciclo de vida del servidor efímero se corrigió para cerrar sólo el creado por el workerAPI; servidores configurados/preexistentes no se cierran.

## Risks

El perfil sigue limitado a2027 y runtime local development/test. Hoy2026 el defaultCLI no puede publicar un mes soportado; devuelve2. Extender calendario/cobertura requiere otro alcance. Los relojesQA2027 no son una simulación operativa del producto. No se ejecutó un piloto, despliegue ni migración en DBcompartida.

La caché guarda agregados sintéticos en directorios privados por entorno/país; no guarda eventos, DSN ni información de pacientes. El presupuesto100000/SELECT es técnico, no una certificación de rendimiento clínico. Ante caída total deDB, un diagnóstico secundario queda pendiente; no se inventa evidencia durable. Los contratos públicos permanecen cerrados y una publicación confirmada no se convierte en fracaso por evaluación opcional.

No hay aprobación real de Claire para tratamiento clínico, retención real ni transferencias internacionales. El incremento no procesa PHI ni datos de pacientes reales/simulados, no cambia autenticación/autorización y no permite usos reales por inferencia.

## Corrective recommendations

Ninguna corrección pendiente para los cambios autorizados y verificados. Mantener R06visible y abordar la ampliación del calendario sólo en un encargo separado con sus controles de cobertura. Las operaciones Git y la aplicación compartida de migraciones requieren autorización separada; no son condiciones satisfechas por este PASS.

## Final status

**PASS** para la remediación autorizada del prototipo sintético regional2027, con criterios y validaciones verificados. No equivale a conformidad de ejecución para todos los años, aprobación clínica, piloto o producción. La clasificación general de R06 y el checklist de CLI permanece parcialmente conforme; no se presenta el ejercicio sin límites como completamente operativo.
