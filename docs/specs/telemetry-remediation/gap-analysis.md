> **Estado vigente tras ampliación:** fuentes/cincoeventos/campos (GAP001), dedup/receipt (002/003), reporte (006), contratoempty y ubicación (009/013/014) resueltos en el alcance técnico aprobado. PostgreSQL autorizado/verificado (005), ramas integradas (010), métricas y pruebas actuales verificadas (011/012). Gobernanza/calendario y publicación de fuentes (004/007/008) conservan dependencias explícitas. Las observaciones siguientes son la baseline histórica.

# Hipótesis verificadas

| Gap | Resultado | Evidencia | Causa | Tarea |
|---|---|---|---|---|
| GAP-001 | Confirmado | Faltan cuatro eventos canónicos y campos negocio; completed no es alias autorizado | CONTRACT_DRIFT | T05 |
| GAP-002 | Confirmado | INSERT sin restricción persistente de eventId | INCOMPLETE_IMPLEMENTATION | T02 |
| GAP-003 | Confirmado | Sólo timestamp de hecho | INCOMPLETE_IMPLEMENTATION | T02 |
| GAP-004 | Confirmado parcialmente | Briefing pipeline sin seguimiento; briefing telemetry en EX01 versionado | UNKNOWN_ROOT_CAUSE | T01 |
| GAP-005 | Resuelto por decisión | PostgreSQL sustituye Supabase; probar integración real | AUTHORIZED_DEVIATION | T04 |
| GAP-006 | Confirmado | Reporte EX04 nunca encontrado en historia | INCOMPLETE_IMPLEMENTATION | T03 |
| GAP-007 | Pendiente | Gobernanza nueva no se hereda de inventario | MISSING_BUSINESS_DECISION | T05 |
| GAP-008 | Pendiente | Calendario, lotes y departamentos requieren ratificación | MISSING_BUSINESS_DECISION | T05 |
| GAP-009 | Parcial | Tres contadores vigentes; TypeAdapter autorizado; empty batch 422 | CONTRACT_DRIFT | T02 |
| GAP-010 | No confirmado | Ramas históricas integradas; no reporte recuperable | UNKNOWN_ROOT_CAUSE | T01 |
| GAP-011 | Confirmado | level=info uniforme; análisis debe derivar fallo de status/outcome | INCOMPLETE_IMPLEMENTATION | T03 |
| GAP-012 | Confirmado | Requisitos formativos/DevTools no cubiertos por regresión backend | INSUFFICIENT_TEST_COVERAGE | T04 |

No atribuir a validate-delivery un PASS global de EX01–04: los informes previos acotaban su alcance. La omisión del briefing específico y las pruebas de los contratos derivados explican cobertura insuficiente; motivación humana desconocida.

GAP-013: lote vacío422 frente a envelope-array200 de EX03. CONTRACT_MISMATCH, decisiónD06. GAP-014: analysis.py funcional vive en paquete de API vigente, no en services/telemetry literal; ARCHITECTURAL_MIGRATION, disposición académica pendiente. No se registran como AUTHORIZED_DEVIATION sin aceptación específica.
