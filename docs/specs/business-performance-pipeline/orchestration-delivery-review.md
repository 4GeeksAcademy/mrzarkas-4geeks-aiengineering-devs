# Revisión de entrega — Prefect y programación mensual local

## Tarea y referencia

Cierre del incremento el 2026-12-18. Rama `fix/telemetry-reconciliation-and-remediation`,
base `6328b4a`, sin commits nuevos. El desarrollador respondió «si autorizo» a la
comprobación adicional bloqueada. Se ejecutó por la vía de revisión autorizada.
Alcance y criterios: orchestration-plan.md. Revisión read-only con validate-delivery;
informe y evidencias escritos por la autorización SDD separada del encargo original.

## Resultado y cambio final

La comprobación detectó un fallo real: un executor podía devolver Completed sin
marker de PostgreSQL; al fallar la comprobación en el último intento, el worker
conservaba aquel estado. El handler ahora asigna Failed/RUN_FAILED cuando no hay
publicación confirmada y se agotan los intentos. Los intentos anteriores mantienen
Pending/STORAGE_UNAVAILABLE; un marker confirmado conserva Completed, incluso tras
un ACK perdido. Es el único cambio de producto de este cierre, una línea en jobs.py.

## Archivos inspeccionados

Contexto obligatorio, índice/conventions del Memory Bank, Rules01/02/03/04/05/07/08/
09, skill y README raíz/services/API/reporting. Política y plan del incremento,
worker/scheduler/orchestration, test dirigido, runner QA y migraciones existentes.
Diff de este cierre contrastado con baseline SHA; XML dirigidos y full, guard de
originales/política, lista completa de archivos y revisiones anteriores.
No se modificaron fuentes, reglas, Memory Bank, auth, migraciones, dependencias,
frontend, CI ni infraestructura compartida durante este cierre.

## Matriz de aceptación

| ID | Estado | Método y evidencia |
|---|---|---|
| OP-01 | PASS | Prefect3.9.5, lock/sync frozen offline y117paquetes compatibles en evidencia previa; dependencias intactas en este cierre |
| OP-02 | PASS | Calendario/cronUTC/dos meses/año2027 y deadlines contrastados; pruebas de calendario incluidas en full |
| OP-03 | PASS | Enqueue concurrente idempotente y filtro regional; test dirigido: solicitud manual bloquea el mes, el scheduler retoma tras estado terminal |
| OP-04 | PASS | Tres tasks Prefect reales, retry transitorio y Failed/Incomplete sin cobertura, incluidos en full |
| OP-05 | PASS | Test dirigido rechaza Completed sin marker; commit ACK perdido/replay y marcador inmutable verificados por tasks/full |
| OP-06 | PASS | Guard pre-engine local/Cloud, parámetros UUID-only y fixtures sintéticos, no control/conexión/eventos serializados |
| OP-07 | PASS |PASS exit0,983tests/0skips57.29s; AST/JSON/diffcheck/guardSHA y staging vacío |

## Matriz validate-delivery

| ID | Estado | Evidencia |
|---|---|---|
| AC-01 | PASS | Lecturas obligatorias ordenadas de esta sesión y Rules aplicables |
| AC-02 | PASS | KPI exactos, monedas separadas, cobertura obligatoria; sólo prototipo sintético, sin afirmaciones clínicas |
| AC-03 | PASS | Corrección en app/reporting existente; ninguna segunda aplicación o servicio |
| AC-04 | PASS | uv y arquitectura intactos; Rules/Memory sin cambios |
| AC-05 | PASS | Autorización expresa de prueba/cierre; corrección necesaria en worker del incremento ya aprobado; protegidos intactos |
| AC-06 | PASS | Sin datos sanitarios reales/secretos; fixtures y errores fijos; hashes de originales intactos |
| AC-07 | PASS | Guard dirigido1PASS y PASS exit0,983tests/0skips57.29s; regresión de Management dirigida1PASS, ningún skip |
| AC-08 | PASS | Siete criterios OP verificados por código, pruebas e informes |
| AC-09 | PASS | Sólo jobs.py/selector QA y evidencia; baseline previa preservada, sin staging/commit |
| AC-10 | PASS | Resultados iniciales preservados, XML final y checksJSON; autorización y bloqueos históricos documentados |

## Comandos y resultados

- `run_validation.py <QA-retenido> --prepared --orchestration-guards`: FAIL inicial,
  un caso, estado Completed sin marker en último intento. XML conservado como
  orchestration-guards-initial-tests.xml. Corrige jobs.py, sin alterar el test.
- Mismo comando después de corregir: PASS exit0,1test/0skips1.27s,
  orchestration-guards-tests.xml. Comprueba exclusión manual/scheduled y marcador.
- `run_validation.py <QA-nuevo1> --full`: FAIL1/983,982pasadas/0skips65.36s.
  Las siete pruebas de orquestación pasaron. Falló la captura asíncrona existente
  de Management (0eventos, productor con timeout100ms); su código no fue cambiado.
  XML preservado: orchestration-closure-first-full-tests.xml.
- `run_validation.py <QA-nuevo1> --prepared --full --management-regression`:
  PASS exit0,1test/0skips1.53s, mismo perfil full. Sólo se añadió selector QA para
  aislar esa comprobación; no se modificó productor, autenticación ni assertions.
- `run_validation.py <QA-nuevo2> --full`: PASS exit0,983tests/0skips57.29s.
  Base tmpfs fresca y separada para Prefect; contenedores anteriores detenidos
  antes de ejecutar. business-final-tests.xml contiene la suite final completa.
- GuardSHA/AST/JSON/gitdiffcheck/staging vacío: PASS. Originales4, política
  `93745d8cf7d062b55742bb18e89ebb6875ad529c181dc167fb8d6331bec886e5`, auth,
  Rules/Memory/oldmigrations y cambios previos preservados.
- Se conserva la suite anterior982 como orchestration-prior-full-tests.xml.
  orchestration-tests.xml es el subconjunto derivado de7casos del full final;
  no se presenta como una nueva ejecución enfocada.

## Riesgos y recomendaciones

La primera repetición mostró una captura intermitente en la prueba existente de
Management; pasó por separado y en la repetición completa sin cambiar el productor.
El timeout100ms de ese módulo merece seguimiento independiente bajo carga; no se
amplía ni se desactiva en esta entrega.

Prototipo local opt-in y calendario2027 únicamente. Sin deployment/Cloud/piloto/
producción, alarma SLA, multimes backfill o emisor real automático de cobertura.
Enero2028 exige ampliar la referencia aprobada; datos ausentes requieren controles
y una nueva solicitud manual supervisada. Retención/SSO/calendario corporativo y
revisión real de Claire siguen pendientes para un uso real, fuera de este cierre.
Los contenedores temporales de este cierre se detuvieron; no volúmenes compartidos
alterados. No hay recomendaciones correctivas pendientes dentro del alcance.

## Estado final

**PASS** del incremento de Prefect/programación mensual del prototipo sintético.
Bloqueo previo resuelto tras autorización expresa y pruebas. No autoriza piloto,
producción, commit, push, PR ni despliegue.
