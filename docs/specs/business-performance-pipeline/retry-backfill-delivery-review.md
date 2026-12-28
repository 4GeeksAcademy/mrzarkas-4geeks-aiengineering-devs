# Revisión de entrega — retry y backfill interno

## 1. Task
Continuar el ejercicio tras reconciliación: escenario de staging1.412/847 deT11 y backfill interno deT13. El desarrollador pidió «continuemos con el ejercicio entonces». CriteriosRB01–08 en retry-backfill-plan.md; sólo prototipo sintético local, sin cambiar contratosHTTP, fuentes ni migraciones existentes.

## 2. Change reference
Rama feature/business-performance-pipeline-design, HEADb5d0fd3. Implementación/evidencias locales sin commit/push. Test final en copia aislada del working tree; fuentes Python finales coinciden byte a byte con esa copia. No se declaraT13niParte2completas.

## 3. Files inspected
Contexto obrigatório/Memory/Rules en orden, convenciones y README raíz/services/API/reporting/data/docs/skills/QA; validate-delivery. Código de publicación/extracción/transformación/controles, migraciones0019–0023, tests existentes y nuevos; enunciado empresarial sin modificar; Git/diffs/baseline de95archivos.

Cambios de producto: app/reporting/backfill.py. Pruebas: tests/reporting_test_database.py y test_business_retry_backfill.py. Guías bilingüesapp/reporting/README. Documentación de diseño/spec/plan/tasks/readiness/reconciliación, plan/review/checks y seisXMLdelincremento. Código de telemetría, contratos/auth y migraciones previas se preservan.

## 4. Acceptance matrix

| ID | Estado | Método / evidencia |
|---|---|---|
| RB01 | PASS | Dos casos rollback/ACK:847keys observadas dentro del INSERTreal; rollback sin checkpoint/publicación; ACK confirma1.412 |
| RB02 | PASS | Retry1.412keys únicas, mismooutput_hashque ejecución limpia; una fila mensual y14.12USD |
| RB03 | PASS | Replaymarker idéntico, nueva revisión suma una generación, conservaUUIDdestino |
| RB04 | PASS | Dos meses confirmados; replay tras dispose/reinicio mantiene generación1 |
| RB05 | PASS | Falta control: mesIncomplete/sin publicación, batchIncomplete; otro mes válido conservado |
| RB06 | PASS | Controles cambiados con mismoUUIDrechazados; scope/año inválidos; identidad durable verificada antes de reutilizar marker |
| RB07 | PASS | Planificación anterior/nueva/eliminada sin modificar snapshots; control de instancia ajena se rechaza antes del procesador |
| RB08 | PASS |990tests/0fallos/0errores/0skips74.697s; tresguards puros y un caso Inventorydirigido; scope/AST/secret/diffguards |

| AC validate-delivery | Estado | Evidencia |
|---|---|---|
| AC-01 contexto | PASS | Lecturas obligatorias/Rules/README |
| AC-02 negocio | PASS | Cuatro KPI y grain conservados;1412son entradas de staging, no clínicas inventadas; monedas separadas |
| AC-03 arquitectura | PASS | Nuevo módulo en paqueteapp existente; sin segundo servicio ni dependencia |
| AC-04 Rules | PASS | uv/estructura/SDD/bilingüe; Rules/Memory intactos |
| AC-05 autorizaciones | PASS | ContinuaciónT11/T13solicitada; ningún contratoHTTP/migración/protegido modificado |
| AC-06 secretos/PHI | PASS | Sólo suministros sintéticos; control por instancia/país; conexionesQAefímeras no expuestas ni comprometidas |
| AC-07 validaciones | PASS | Suite final990yguards; resultados iniciales conservados, sin ocultar fallos |
| AC-08 criterios | PASS del incremento | RB01–08verificados; corrección completa de fuentes y esquema fuera de este cierre |
| AC-09 alcance | PASS | Deltas acotados;87archivos preexistentes ajenos intactos; HEAD/staging preservados |
| AC-10 evidencia | PASS | XML/checks/SHAs/código; siete casos derivados del fullfinal, no otra ejecución enfocada |

## 5. Validation commands and results

- qa/start_database.py + qa/run_validation.py <estado_privado> --retry-backfill en copia temporal: seis casosPASS12.84s, sobre bases propias en contenedorQA; no se usan.env ni volúmenes existentes.
- pytest de tres guards puros:3PASS1.31s. El guard nuevo comprueba rechazo de instancia antes de escrituras.
- qa/run_validation.py <estado_privado> --full, orden normal y base fresca:990PASS74.70s,0skips. Los siete casos nuevos se conservan como subconjunto XMLdelfull; no se afirma una nueva ejecución enfocada de7.
- Caso Inventoryexistente con perfilfull, aislado:1PASS1.36s; siguiente full990PASS.
- AST/JSON/XML/guard de archivos/24EARS/18criterios/link/fences/diffcheck:PASS. La revisión final registra resultados en retry-backfill-checks.json.
- Contenedores tmpfs propios detenidos al terminar; nuevas bases de cada test sólo dentro de ellos. NoDROP/DELETEenbases compartidas ni cambios de configuración.

Primer intento enfocado:28tests,21pasados/7fallos existentes de extracción al ejecutar publicación antes de extracción sobre sus fixtures comunes. Los seis nuevos pasaron; se repitió respetando el orden normal en bases frescas. Primer fullconguard:989pasados/1fallo de capturaInventory7/8; no se cambió productor ni assertion. Pasó aislado y después en el fullfinal. XMLiniciales permanecen históricos/fallidos. La suite previa989sinelúltimoguard fuePASSyqueda identificada en archivos temporales, no sustituye990final.

## 6. Risks
La tabla local0022añade cuatro columnas de linaje a las diez delbriefing; la reconciliación anterior afirmaba erróneamente esquema físico exacto. Se corrige la documentación yT08siguePARTIAL; aceptar la desviación o cambiar almacenamiento requiere alcance separado. No se edita0022ni se elimina metadata.

T13dispone de backfillmultimesinterno y planificación de ambos grupos, pero no resuelve precedencia de revisiones conflictivas ni modifica fuentes inmutables. Cada mes tiene su commit; no se promete atomicidad entre meses. El control manual es interno/confiable, no una concesión de permisosHTTP. Nueva revisión requiere nuevoUUIDdebatch. El calendario sigue2027; heartbeat/operación, matrizACcompleta, subflows y cierreGit quedan pendientes.

La prueba de captura existente fue intermitente bajo carga; merece seguimiento separado, sin atribuirla al nuevo algoritmo ni desactivar su timeout. No hayPHIreal/simulado, Cloud, piloto/producción ni gobernanza real aprobados.

## 7. Corrective recommendations
Resolver aceptación/corrección del esquema y la semántica de revisiones de fuente antes de cerrarT08/T13. CompletarT14/T16/T17sobre candidato aislado. No tratar990testscomo cierre automático deParte2ni publicar todos los archivos del workingtree por inferencia.

## 8. Final status
PASS para este incremento sintético de retry y backfill interno. Parte2sigueparcial; no equivale a aceptación académica, datos reales, producción ni commit/push.
