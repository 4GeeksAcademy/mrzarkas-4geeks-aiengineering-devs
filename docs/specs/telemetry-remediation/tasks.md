> Continuación vigente: cinco tipos con outbox, captura de observaciones autorizadas,
> fecha de catálogo transaccional y escaneo regional con checkpoint. No prueba
> completitud retrospectiva/mensual ni cierre de calendario/gobernanza/Parte2.
> La limitación histórica de caducidad/rechazo best-effort queda sustituida en este
> alcance por observations-plan.md y la revisión de observaciones actual.

> Estado vigente del outbox, 2026-12-17: entradas/salidas y activaciones de
> umbral guardan captura en la transacción. Publicador regional con reintentos,
> ACK durable y recuperación tras reinicio real verificado. Backend877/118,
> Chrome/SQL y upgrade sin backfill pasan. Las propuestas históricas inferiores
> quedan resueltas sólo para esos tres tipos y el ámbito sintético habilitado.
> Caducidad/rechazo, calendario y gobernanza/Parte2 permanecen pendientes.
> Véase outbox-plan.md y outbox-live-restart.json.

> Actualización vigente 2026-12-17: parche de seguridad aprobado y aplicado.
> Next16.4.5/Vite8.3.7 y transitivas; audit0advisories,78tests,tipos/build,
> instalación congelada y Chrome/SQL pasan. Evidencia en security-review.md.
> Las menciones inferiores a aplicación pendiente son historia sustituida por
> esta aprobación; gobernanza/calendario/outbox/Parte2 permanecen pendientes.

# Tareas trazables

| ID | Descripción | Requisitos | EX | Dependencias | Archivos | Aceptación / pruebas | Estado | Commit |
|---|---|---|---|---|---|---|---|---|
| T01 | Discovery, manifiesto, forense y baseline | TEL-REM-010/012 | todos | contexto | este SDD | originales/hash/Git/baseline849 | DONE | no commit |
| T02 | Ledger, metadatos de recepción e idempotencia | TEL-REM-001–005 | EX03 | T01 | app/telemetry, nueva0015, tests | PostgreSQL carrera/reinicio/conflicto/upgrade y ocho columnas, final-tests.xml/live-results.json | DONE | no commit |
| T03 | Análisis técnico y endpoint/caché | TEL-REM-006–009 | EX04 | T01,T02 | app/telemetry/analysis.py, report.py, router.py, pyproject/uv.lock | tres golden, HTTP, SQL filtros, TTL y ámbito, pruebas/HTTP reales | DONE | no commit |
| T04 | Regresión y E2E persistencia→reporte | TEL-REM-001–010 | todos | T02,T03 | tests y QA | 865 PASS +106 enfocadas +90 Node +78 frontend +browser/SQL | DONE | no commit |
| T05 | Eventos exactos y fuentes negocio | TEL-REM-011 | EX01/02/03 | D01/D03 aprobadas; D04/D05 sólo uso real | Inventory/contracts/productores | operaciones reales con campos históricos aprobados | DONE_SYNTHETIC | no commit |
| T06 | Readiness y revisión entrega | TEL-REM-012 | todos | T04, estado explícitoT05 | readiness, delivery-review | gates individuales/evidencia y no éxito falso | DONE_WITH_OPEN_REQUIREMENTS | no commit |

T05 implementada tras aprobación: fuentes, snapshots, cinco eventos, camposUI y catálogo. D04/D05 de operación real pendientes, no bloquean el alcance sintético autorizado. T02/T03 DONE sólo en alcance técnico sintético; no cierran diferencias originalesD06/ruta ni entrega global. Ningún commit creado.

Evidencia ampliación: business-focused-tests.xml, business-final-tests.xml, business-browser-results.json, business-legacy-upgrade.json. Money precision50 verificada en límites aceptados; source-country ID/key revalidados.

Continuación: conciliación interna de sólo lectura implementada y validada (865/106, HTTP/SQL), sin garantizar publicación completa. Propuesta de seguridad preparada/probada en copia temporal; aplicación pendiente de autorización. source-completeness.md y security-review.md registran límites y evidencia.
