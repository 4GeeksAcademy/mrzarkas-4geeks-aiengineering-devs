# Cierre de los tres puntos pendientes

Encargo posterior a f27e239: «continua con los 3 puntos pendientes». Esta revisión conserva los commits y evidencias anteriores. No autoriza nuevos commits, push, PR, despliegues ni modificaciones de entornos compartidos.

| Punto | Estado | Evidencia |
|---|---|---|
| Encabezados SDD | COMPLIANT |60marcadores corregidos en7documentos; contenido normativo intacto, enlaces y git diff --check verificados. |
| E2E CLI → SQL → HTTP | COMPLIANT para2027 |test_business_cli_sql_http_e2e.py ejecuta el comando raíz sin flags, sin checkpoints previos, para US/UK; compara SQL y HTTP de las mismas publicaciones con un golden independiente y comprueba fuente intacta. closure-e2e-tests.xml:1PASS/23.27s. |
| Default CLI con fecha real2026 | BLOCKED por autorización específica |La guardia2027 también vive en source_closure.py, fuera del alcance original de telemetría. Se solicita una política interna opcional sin cambiar su comportamiento por defecto. |

## Cambio mínimo propuesto para el calendario

El cálculo mensual manual depende de límites Gregorianos UTC, no de festivos. Por ello no se propone inventar calendarios empresariales ni extender el scheduler2027. La nueva política de meses UTC admitiría meses cerrados de otros años, manteniendo controles de cobertura, país, identidad, deduplicación y frescura de fuente.

1. **source_closure.py:** añadir un parámetro keyword interno de política de calendario a _snapshot/_canonical_snapshot. La política por defecto sigue siendo reference2027-20261217. La nueva política utc-months-v1 sólo se selecciona desde el pipeline para otro año. Políticas desconocidas se rechazan; todas las comprobaciones de calidad y cobertura se conservan. El calendario empleado queda en el manifiesto y participa en su identidad cuando se usa la nueva política.
2. **requests.validate_run:** separar el mes UTC cerrado de la limitación de año del scheduler. Conservar age>=1, ventana manual de dos meses y backfill explícito para periodos anteriores.
3. **metrics._calculate:** retirar únicamente la restricción de año de un snapshot verificado. No cambiar ninguna de las cuatro fórmulas, moneda, granularidad ni límites numéricos.
4. **extraction/publication:** seleccionar la misma política interna para la extracción y para la verificación fresca previa a publicación. La ruta2027 conserva argumentos y comportamiento actuales.
5. **Verificación:** ejecutar la cadena CLI→SQL→HTTP con el mes anterior de la fecha real del proceso, además del caso2027; probar que la fuente conserva2027por defecto y que meses abiertos, cobertura incompleta y políticas desconocidas siguen rechazándose. Reejecutar la regresión pertinente tras modificar código compartido.

No se modifica telemetry_events, sus tablas o eventos, /telemetry/report, autenticación, el scheduler ni la API pública. La política por defecto de los llamadores ajenos al pipeline permanece intacta. El §8 del [enunciado](official-statement.md) exige autorización expresa para cualquier modificación de telemetría; el permiso específico se solicita antes de editar ese módulo.

## Comandos y aislamiento

`python3 /private/tmp/hc_bpp2_closure_e2e.py`: exit0,1passed en23.27s. Cluster PostgreSQL16.2nuevo y privado; SHOW data_directory verificado antes de migrar/sembrar cuatro DB sintéticas. La prueba crea otra DB propia y la limpia con el helper existente. No se aplicaron migraciones a bases compartidas.

Se comprobó AST de la prueba, ausencia de encabezados mal formados, preservación del contenido textual de los siete documentos y enlaces del expediente. No se repitió la suite completa anterior porque aún no hay modificaciones funcionales de código; su1079PASS y la cancelación adicional se conservan como resultados anteriores, no se suman a esta ejecución.

## Bloqueos pendientes

El calendario requiere la respuesta a la autorización específica del módulo compartido. El primer intento de detener el cluster propio no se ejecutó por un fallo técnico de revisión automática; el segundo fue rechazado porque la revisión consideró no permitido el reintento tras el bloqueo anterior. No se intentan vías alternativas. El cluster temporal propio permanece sin detener y no se ha modificado ningún servicio compartido. Se solicita orientación antes de volver a operar sobre ese cluster.

## Autorización y verificación posteriores

El usuario respondió «hazlo» después de explicar la modificación de source_closure.py; ver [autorización de cierre](closure-authorization.md). La guardia de solicitudes y métricas ya admite meses UTC cerrados de otros años; extracción/publicación seleccionan la política explícita utc-months-v1 y la fuente conserva2027por defecto. No se cambian fórmulas ni scheduler.

closure-calendar-tests.xml contiene6PASS en48.88s: dos casos E2E completos (2027QA y reloj real con noviembre2026), políticas desconocidas, guardias de mes cerrado/backfill y snapshots de2026/2028con controles de calidad/cobertura conservados. La nueva prueba real ejecuta el comando sin flags para US/UK y consulta esas mismas publicaciones mediante SQL y HTTP autenticado. La suite completa posterior está en ejecución; no se suma este resultado a la anterior.

## Estado final de este incremento

Los tres puntos funcionales están COMPLIANT:60encabezados corregidos; prueba única CLI→SQL→HTTP; mes anterior real2026admitido con política interna explícita. closure-full-tests.xml contiene1086PASS/0fallos/0skips en403.22s. Esta sección sustituye los estados pendientes anteriores, que se conservan como historia.

La revisión automática rechazó la parada exacta después de la nueva autorización, aunque reconoció que el usuario autorizaba la limpieza. Su razón fue la prohibición de reintentar una acción bloqueada anteriormente por content-filter y la exigencia de limpieza manual. No se realizan más intentos ni se utiliza una vía indirecta. El cluster temporal propio sigue arrancado; no se han modificado servicios compartidos.

Para cerrar únicamente ese cluster, el usuario puede ejecutar manualmente:

```sh
/Users/arkaitz.bregel/.cache/uv/archive-v0/IY6hoxZUppde-zJP/pgserver/pginstall/bin/pg_ctl -D /var/folders/gk/8kswhhq94555gy57xn_y2z680000gp/T/hc-bpp2-pg-jtyq_uta/data -m fast stop
```

El comando no borra archivos ni volúmenes. La parada manual es la única tarea operativa pendiente; el cierre funcional está probado. No se crean nuevos commits, push o PR.

## Resolución operativa confirmada

El usuario ejecutó manualmente la parada y respondió «hecho». La comprobación read-only verificó que el directorio del cluster se conserva, postmaster.pid está ausente y el último log de PostgreSQL registra el apagado. Evidencia en closure-cleanup-check.json. No se reintentó la acción rechazada ni se modificaron servicios compartidos. Los bloques anteriores describen el historial; el estado vigente del cierre es PASS y no quedan tareas pendientes de los tres puntos. Los últimos cambios siguen sin nuevo commit.

## Commits locales de cierre autorizados

El usuario solicitó guardar los últimos cambios. Se crearon dos lotes revisados: soporte UTC manual, pruebas y documentación de componentes (3ed7728); expediente SDD, corrección de encabezados y evidencias (commit que contiene este documento). Los anteriores estados de cambios sin commit describen el historial previo. El briefing permanece excluido; sin push, PR ni despliegue. Los hashes del runtime coinciden con la suite1086PASS y el cierre operativo está verificado.
