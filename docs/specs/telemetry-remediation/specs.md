# Especificaciones EARS

Prioridad P0 en cada fila. Fuentes completas en requirements-reconstruction. Evidencia esperada es aceptación, no ejecución anticipada.

| ID | EARS | Fuente / EX | Dependencia / tarea | Aceptación y método |
|---|---|---|---|---|
| TEL-REM-001 | WHEN a valid batch is received THE system SHALL durably acknowledge only after the transaction commits. | EX03-REQ-009/010/011 | T02 | HTTP mixto y rollback |
| TEL-REM-002 | WHEN eventId repeats with identical projected content THE system SHALL confirm existing persistence without inserting another telemetry row, including concurrent requests. | EX03-REQ-004; compatibilidad BPP-REQ-008 | T02 | carrera, reintento y nueva sesión PostgreSQL |
| TEL-REM-003 | IF eventId repeats with conflicting content THEN the system SHALL reject the conflicting item without overwriting historical data. | EX03-REQ-004; BPP-REQ-008 | T02 | lote mixto y conflictos históricos |
| TEL-REM-004 | The system SHALL preserve eight telemetry columns and three analytical indexes, adding identity/receipt metadata in a companion table only. | EX03-REQ-002/003 | T02 | schema PostgreSQL y upgrade histórico |
| TEL-REM-005 | WHEN a new event reaches storage THE system SHALL retain its original event time and actual UTC receipt time; historical unknown receipt times SHALL remain null. | dependencia temporal BPP-REQ-006/011 | T02 | tardíos/fuera de orden/upgrade |
| TEL-REM-006 | The system SHALL expose three independent vectorized Pandas metrics filtered by SQL event type and UTC half-open interval. | EX04-REQ-002–009 | T03 | golden SQL, dimensiones nulas y vacíos |
| TEL-REM-007 | WHEN GET /telemetry/report has missing date parameters THE system SHALL resolve one UTC seven-day period and return period plus technical metrics. | EX04-REQ-010–012 | T03 | HTTP default/fechas ISO |
| TEL-REM-008 | WHILE the same report scope and requested period remain cached for60 seconds THE system SHALL return its cached result without recomputing. | EX04-REQ-013 | T03 | reloj controlado, TTL/concurrencia/cache bound |
| TEL-REM-009 | IF report access is anonymous, outside approved technical roles or outside synthetic environments THEN the system SHALL deny access without exposing rows or SQL. | AGENTS; REM-010 | T03 | 401/403/404/503; ámbito general |
| TEL-REM-010 | The system SHALL retain original sources, approved TypeAdapter/Bearer capture and unaffected applications without implementing the business pipeline. | EX02/03; alcance solicitud | T01/T04 | hashes/diff/regresión |
| TEL-REM-011 | WHEN business events are emitted THE system SHALL use exact briefing names and approved historical cost/clinic/department/batch sources. | EX01-REQ-002/016; EX02-REQ-011; BPP-REQ-004/005 | T05 | productores reales; pendiente D01–05 |
| TEL-REM-012 | The system SHALL report every mandatory exercise criterion and pipeline dependency with evidence and preserve unimplemented BPP tasks as pending. | REM-001/013 | T06 | matriz/review |
