# Matriz final — Parte 2 técnica local

Fuente de evidencia: [suite final](part2-full-tests.xml), 1.018 pruebas/0 fallos/0 errores/0 skips. [Mapa verificable](part2-acceptance-matrix.json) relaciona cada fila con nombres reales del XML; no es otra ejecución. Todos los PASS se limitan al perfil sintético ratificado, no a producción ni aceptación docente.

## Criterios AC01–12

| ID | Criterio | Estado | Evidencia y disposición |
|---|---|---|---|
| AC01 | Cuatro KPI/grain/tabla/cadencia | PASS del alcance | Perfil2027, roster sintético12 y diez columnas activas. 3 casos asociados. |
| AC02 | Calidad sin publicación inválida | PASS del alcance | Coste, moneda, fecha, clínica/departamento, lote/episodio y límites. 17 casos asociados. |
| AC03 | Golden exacto | PASS del alcance | 30.75USD/7.50GBP;counts2/1/1; duplicados de episodio/lote no suman. 3 casos asociados. |
| AC04 | Dedup y conflicto | PASS del alcance | Mismo eventId/hash cuenta una vez; conflicto bloquea. 3 casos asociados. |
| AC05 | Retry1412/847 | PASS del alcance | E1:1412 claves de staging de entrada;847 parciales; rollback/ACK/retry/hash y grain mensual correcto. 5 casos asociados. |
| AC06 | Tardíos/correcciones/grupos | PASS del alcance | Detecta removidos sin borrar; política ratificada sólo revisiones, sin void/refund/FX. 5 casos asociados. |
| AC07 | Cero vs gap | PASS del alcance | Cobertura positiva permite cero; falta captura conserva última publicación. 3 casos asociados. |
| AC08 | Concurrencia/fencing | PASS del alcance | Un propietario por ventana; token viejo no publica; manual/scheduled excluidos. 3 casos asociados. |
| AC09 | Restart/cancelación/ACK | PASS del alcance | PostgreSQL conserva checkpoints; tres tasks reales y marker para Completed. 7 casos asociados. |
| AC10 | HTTP202/lectura/polling | PASS del alcance | 54operaciones totales; tres rutas normativas+polling; Pending cancelado200 sin nuevo enum. 11 casos asociados. |
| AC11 | Privacidad/RO/monedas/scopes | PASS del alcance | Fuentes antes/después iguales; sin PHI/payload libre/FX. Gobernanza real fuera del cierre sintético. 3 casos asociados. |
| AC12 | Regresión/límites | PASS del alcance | E2:restricción documental deParte1;Parte2aditiva autorizada. Handler/analysis/clases/migraciones originales conservados. 4 casos asociados. |

## Doce escenarios

| # | Escenario | Estado | Evidencia y límites |
|---|---|---|---|
| 1 | Evento duplicado/recepción distinta | PASS del alcance | Recepción distinta no decide dedup. |
| 2 | Carga parcial847/1412 | PASS del alcance | Equivalencia E1 explícita. |
| 3 | Stockout tardío | PASS del alcance | Cuatro tipos con receiptMarch/eventJanuary; stockout pertenece al mes del hecho. |
| 4 | Hora sin eventos con consumo real | PASS del alcance | Gap de una hora bloquea la partición mensual completa; no inventa cero. |
| 5 | Burst de entradas/backlog | PASS del alcance | E3:histograma QA por event_time; no detector ni SLA de ingesta. |
| 6 | Baja diaria brusca | PASS del alcance | E3:lunes comparables3vs1; control completo confirma baja real; gap posterior bloquea; sin extrapolar. |
| 7 | DB falla tras transformar | PASS del alcance | Fallos inyectados de transacción y recuperación durable, no corte de una base compartida. |
| 8 | Cliente offline | PASS del alcance | Un batch de dos meses, orden invertido, UUID/event_time conservados; retries estables. |
| 9 | POSTcaptura ACK ambiguo | PASS del alcance | Capturas físicas duplicadas probadas; dedup semántico ETL. No modifica capture handler. |
| 10 | Dos corridas misma ventana | PASS del alcance | Carreras reales PostgreSQL; un request/propietario. |
| 11 | Dominio cambia retroactivamente | PASS del alcance | Hash/mes/clínica/coste ratificados; grupos viejos/nuevos y source intacto. |
| 12 | Falta coste obligatorio | PASS del alcance | Coste inválido bloquea; no se convierte en gasto0. |

## Equivalencias y límites explícitos

**E1 — 1412/847:** la prueba reproduce literalmente esas cantidades en staging de
entradas y verifica rollback, ACK perdido, retry, claves únicas y hash limpio.
La salida es clínica-mes:1412 eventos de una clínica producen una fila, no1412
clínicas inventadas. Se conserva el requisito normativo de grain; no se afirma
que1412 sean filas del reporte mensual de12clínicas. La aceptación docente de
esta equivalencia queda separada del PASS técnico.

**E2 — alcance:** AC12 recoge una restricción de Parte1 documental. La Parte2
introduce código/migraciones nuevos autorizados; conserva el reporte/análisis de
telemetría, contratos originales, clases de modelo existentes y migraciones
anteriores. SourceClosureManifest es aditivo; no modifica TelemetryRecord.

**E3 — diagnóstico:** los histogramas diarios y comparación de días equivalentes
son evidencia de QA/operador. No existe un detector automático de bursts/caídas
ni una regla de alertas calibrada. El runtime sí conserva event_time, reconcilia
cobertura y bloquea publicación incompleta sin extrapolar. No se promete latencia
de ingesta medida a partir de timestamp de evento.

**Correcciones:** se prueban detección de removidos y revisiones por hash de
coste/mes/clínica. No se permite borrar/anular/refund/FX: corresponde a la política
sintética que el propietario ratificó. Fuentes originales no se reescriben.

**Calendario y operación:** sólo2027; SLA/Cloud/deployments/gobernanza real fuera
del cierre académico sintético. No confundir preparación Git o PASS técnico con
commit, push, PR fusionada, aprobación docente o autorización clínica.
