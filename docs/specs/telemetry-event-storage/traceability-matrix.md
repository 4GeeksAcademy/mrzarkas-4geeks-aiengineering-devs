# Matriz de trazabilidad — Telemetry Event Storage

Estado vigente: cobertura **IMPLEMENTED / TESTED / VERIFIED_FOR_LOCAL_SYNTHETIC_SCOPE**; evidencia final en [implementation-status.md](implementation-status.md). La matriz siguiente conserva el diseño inicial y sus evidencias esperadas. Cada requisito obligatorio tiene prueba y tarea prevista. Baseline Git y stub ya verificados no acreditan implementación de persistencia. Los identificadores D01–D08 remiten a plan.md. No hay requisito obligatorio sin test diseñado; la cobertura ejecutada del nuevo almacenamiento sigue pendiente íntegramente.

| Requisito EARS | Diseño | Task | Test | Evidencia esperada / actual |
|---|---|---|---|---|
| TEL-GIT-001 | Discovery Git; D08 | TEL-T00-01,03; TEL-T10-01 | TEST-GIT-001,004 | Actual: rama objetivo desde baseline; futuro diff final |
| TEL-GIT-002 | Discovery baseline | TEL-T00-02,03,04 | TEST-GIT-002; BASE-HTTP-001 | Actual: ancestros/código/JSON y HTTP 200 |
| TEL-GIT-003 | Guard de baseline | TEL-T00-02 | TEST-GIT-002,003 | Actual: ninguna dependencia pendiente; guard documentado; condición no observada |
| TEL-GIT-004 | Guard de preservación | TEL-T00-01,03 | TEST-GIT-001,003 | Actual: limpio sin cambios previos; guard documentado; conflictos no observados |
| TEL-GIT-005 | Registro baseline | TEL-T00-01–05 | TEST-GIT-001,002,004 | Actual: origen/trabajo/SHA/integración/cambios/dependencias en discovery |
| TEL-GIT-006 | D08 protección main | TEL-T00-03; TEL-T10-01,02 | TEST-GIT-004 | Actual: main/origin SHA idéntico, sólo docs en feature |
| TEL-STO-001 | D02 envelope independiente | TEL-T02-01; TEL-T05-01 | TEST-001–004 | Futuro: entrada raw/mixed/scalars, respuestas y conteos |
| TEL-STO-002 | D02 TypeAdapter; ADR-002 | TEL-T02-01; TEL-T06-01 | TEST-002,003,006,012 | Futuro: union existente intacta y validación individual; formulación literal anterior sustituida |
| TEL-STO-003 | D02/D03 validación parcial | TEL-T02-01; TEL-T04-01; TEL-T05-01 | TEST-002,003 | Futuro: filas 3/0 y conteos 5/3/2,4/0/4 |
| TEL-STO-004 | D03 bulk; D04 sinks | TEL-T04-01,02; TEL-T07-01 | TEST-001,002,008,009 | Futuro: una execute SQL multirow y commit real |
| TEL-STO-005 | D02 ACK; D03 commit; ADR-002 | TEL-T04-01; TEL-T05-01 | TEST-001–005,012 | Futuro: ACK received sólo; contadores internos correctos; formulación literal anterior sustituida |
| TEL-STO-006 | D02/D05 envelope/límites | TEL-T02-01; TEL-T05-01 | TEST-004,013,014 | Futuro: 4xx y ninguna inserción |
| TEL-STO-007 | D03 rollback; D04 aislamiento | TEL-T04-01,02; TEL-T05-01; TEL-T07-01 | TEST-005,009,015 | Futuro: fallo execute/commit 503 y 0 filas sin falso accepted |
| TEL-STO-008 | D02/D08 compatibilidad | TEL-T05-01; TEL-T08-01; TEL-T09-01 | TEST-010–013 | Actual: stub HTTP+75 Node; futuro hashes y E2E persistente |
| TEL-STO-009 | D01/D06 inmutabilidad | TEL-T03-01; TEL-T07-02 | TEST-007,009 | Futuro: rutas/privilegios efectivos/metadata y límites owner |
| TEL-STO-010 | D05 mapping/allowlist | TEL-T02-01; TEL-T03-01 | TEST-006,009,010,014 | Futuro: 39 proyecciones y dimensiones reales de inventario/técnicos |
| TEL-NFR-001 | D02/D05 auth/CORS | TEL-T05-01; TEL-T09-01 | TEST-012,013 | Actual: tests baseline CORS/context; futuro cero insert en denegaciones |
| TEL-NFR-002 | D02/D05 límites | TEL-T02-01; TEL-T05-01 | TEST-004,013,014 | Futuro: 20/48 KiB/2 KiB y casos boundary |
| TEL-NFR-003 | D05 tags | TEL-T02-01; TEL-T06-01 | TEST-006,014 | Futuro: allowlist/tipos/nesting/tamaño y no secretos |
| TEL-NFR-004 | D03/D06 pool/sesión | TEL-T04-01; TEL-T07-01 | TEST-005,008,009 | Futuro: rollback, close/pool y una inserción |
| TEL-NFR-005 | D04 sinks best effort | TEL-T04-02; TEL-T08-01; TEL-T09-01 | TEST-010,011,015 | Futuro: movimiento/auditoría no afectados por fallo telemetría |
| TEL-NFR-006 | D06/D08 retención | TEL-T07-02; TEL-T10-01 | TEST-007; DOC-001 | Actual: ausencia de política aprobada y no purgas; futuro diff/permiso/gate |
| TEL-NFR-007 | D05 errores/logs | TEL-T02-01; TEL-T05-01; TEL-T06-01 | TEST-005,014,015 | Futuro: logs/respuestas saneados sin payload ni SQL values |

## Definición de comprobaciones documentales/Git

- TEST-GIT-001: status, rama activa, staged/unstaged/untracked antes de operar; preservación por inspección, sin fabricar cambios ni reset.
- TEST-GIT-002: fetch, main/origin SHA/divergencia, ancestor y presencia efectiva de componentes/paridad JSON; adecuado también ante squash por contrastar código, no sólo historial.
- TEST-GIT-003: revisar guard TEL-GIT-003/004 en discovery/tasks; no integración/cambios conflictivos en esta ejecución, por lo que no se afirma ejecución de un merge bloqueado ni prueba de conflicto real.
- TEST-GIT-004: HEAD de feature=baseline al crear; main/origin permanecen baseline; diff sólo alcance aprobado y ramas previas intactas.
- BASE-HTTP-001: módulo real TelemetryService en Node→FastAPI loopback con claves efímeras/DB deshabilitada, ACK 2 y colas 0. No sustituye TEST-010/012 sobre persistencia.
- DOC-001: enlaces locales, IDs/cobertura, coherencia de estados y diff/manifest, revisión validate-delivery del alcance documental. No sustituye prueba SQL.

## Cobertura y aceptación académica

Diseño: 6 Git+10 almacenamiento+7 NFR cubiertos; 16 tests funcionales futuros y 4 comprobaciones Git. Ejecutado: preflight,78 Python,75 Node y smoke HTTP baseline. TEST-001–016 del nuevo almacenamiento: NOT_RUN; AC-STO-02–10 todavía no VERIFIED. TEL-STO-002/005 anteriores quedan sustituidos por decisión humana; no se oculta la diferencia académica. Supabase literal sustituido por PostgreSQL según ARCH-001 explícita. Readiness documental READY_WITH_CONDITIONS; completitud funcional NOT_IMPLEMENTED, no PASS del ejercicio entero.

## Cobertura ejecutada vigente

Los 23 requisitos tienen evidencia en la matriz de aceptación de implementation-status.md y en backend-tests.xml (849 casos sin skips). TEST-001–009/011–016 tienen pruebas automatizadas del comportamiento aplicable; TEST-010 tiene Chrome y DB independiente. La pérdida física de respuesta no se inyectó en la red: las pruebas de retries frontend y duplicación DB sustentan el riesgo sin garantía exactly-once. Las dos formulaciones literales002/005 fueron revisadas por el desarrollador; no se afirma cumplimiento literal anterior.
