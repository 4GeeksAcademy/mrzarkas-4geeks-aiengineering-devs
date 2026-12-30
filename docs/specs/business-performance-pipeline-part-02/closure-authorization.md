# Autorización del cierre posterior

Después de la valoración de los tres puntos pendientes, el usuario indicó «continua con los 3 puntos pendientes». Se corrigieron los encabezados y se verificó la cadena E2E de2027. Se explicó que la restricción de año también estaba en source_closure.py y que el §8 exigía autorización específica para ese módulo.

Tras explicar las tres guardias de año y el cambio interno mínimo propuesto, el usuario respondió **«hazlo»**. Esta instrucción autoriza completar la ejecución manual con meses UTC de otros años mediante la opción interna del validador compartido, conservando su comportamiento por defecto y los controles de cobertura/calidad. No se modifica la tabla telemetry_events ni sus eventos, /telemetry/report, autenticación, scheduler o calendarios de festivos.

El alcance mantiene datos sintéticos, development/test y PostgreSQL privado. Las fórmulas, monedas, granularidad y contratos públicos permanecen iguales. SourceReplacement y los adaptadores avanzados de revisión/backfill por lotes mantienen sus límites anteriores; la ampliación cubre la ejecución manual mensual y su consulta mediante los contratos existentes.

La misma instrucción permite resolver la parada del cluster propio descrito como asunto operativo separado, volviendo a solicitar la revisión automática con esta autorización posterior. No concede permiso para eludir una nueva denegación, alterar servicios compartidos o borrar datos.

La autorización anterior de Git se limitaba a los tres commits ya creados. Este cierre no crea commits adicionales, push, PR, merge ni despliegue.

## Autorización posterior de commits

Después de completar la parada manual y verificar el cierre PASS, el usuario solicitó crear los commits de los últimos cambios. Se preparan dos commits locales: soporte de meses UTC manuales con pruebas y documentación de componentes; expediente SDD, correcciones editoriales y evidencias. No se autoriza push, PR ni despliegue. La restricción de nuevos commits indicada anteriormente describe la fase previa a esta solicitud.
