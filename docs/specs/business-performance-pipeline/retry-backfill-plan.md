# Retry y backfill interno — incremento del ejercicio

Rama feature/business-performance-pipeline-design, base b5d0fd3. Autorización: «continuemos con el ejercicio entonces», tras proponerT11/T13. Sólo prototipo sintético local; se reutilizan las autorizaciones de los incrementos anteriores, sin cambiar contratosHTTP, políticas, fuentes o migraciones existentes.

## Alcance

- backfill.py: planificación de meses/grupos, UUID estable y replay de checkpoints/publicaciones; controles manuales confiables por mes.
- Pruebas de1.412entradas/847staged antes de rollback, ACK perdido y retry contra ejecución limpia. El destino conserva grain clínica-mes, no se inventan1.412clínicas.
- Backfill multimes interno, parcial por mes; Completed global sólo con todos los markers, sin ceros por falta de cobertura.
- QA en checkout desechable y nuevas bases dentro del PostgreSQLtmpfs propio.
- README bilingües y SDD; desviación de cuatro columnas de linaje en0022 explícita.

## Criterios

| ID | Aceptación |
|---|---|
| RB01 | Se observan847claves de1.412en el SQL de staging; rollback deja0, ACK perdido confirma1.412 |
| RB02 | Retry deja1.412claves únicas, hash igual al limpio y coste14.12USD en una fila clínica-mes |
| RB03 | Replay/commit/revisión conservaUUID y no duplica generación |
| RB04 | Dos meses completos se recuperan tras reinicio sin repetir publicación |
| RB05 | Mes sin control esIncomplete/sin publicación; batch parcial no esCompleted |
| RB06 | Cambio de control con mismoUUID rechaza replay; país/entorno/año inválidos se rechazan |
| RB07 | Se seleccionan grupos anterior/nuevo/eliminado sin modificar snapshots; namespace se conserva |
| RB08 | Regresión normal y guard de código/protegidos pasan; no se borran datos/archivos ni se hace commit/push |

## Pendientes que no se cierran aquí

Precedencia de correcciones de fuentes inmutables, movimientos reales entre grupos, heartbeat/operación y aceptación finalAC01–12. No se modifica0022ni se elimina su metadata: aceptar la desviación física o corregirla requiere alcance explícito. No se habilitanCloud/piloto/producción ni rutasHTTPmultimes.
