# Reconstrucción normativa

Fecha: 2026-12-16, Europe/Madrid. Fuentes originales leídas en orden y conservadas intactas. IDs nuevos no sustituyen TEL-FR, TEL-STO o BPP-REQ. Las filas agrupan instrucciones repetidas entre fases/evaluación; no eliminan condiciones. Obligatorio salvo actividad adicional explícita.

## EX-01

| ID | Requisito | Sección | Entregable | Aceptación / dependencia | Carácter |
|---|---|---|---|---|---|
| EX01-REQ-001 | Leer briefing específico y conservar métricas y vocabulario exactos | Diseño, apertura | docs/telemetry/telemetry-plan.md | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-002 | Catálogo incluye las cinco métricas obligatorias del briefing | Fase 1 | telemetry-plan.md y event-schemas.json | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-003 | Mapear cinco puntos de inventario, incluyendo rechazo directo, validación y umbral | Fase 1 | telemetry-plan.md | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-004 | Explorar autenticación, rendimiento, errores y navegación ampliamente | Fase 1 | telemetry-plan.md | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-005 | Cada evento declara hipótesis y decisión; clasificar obligatorio u oportunidad | Fase 1 | telemetry-plan.md | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-006 | Envelope incluye eventId, timestamp ISO, sessionId, userId, event_type, schemaVersion, requestId y properties | Fase 2 | event-schemas.json | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-007 | Diseñar métricas obligatorias y ocho adicionales en tres categorías | Fase 2 | event-schemas.json | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-008 | Taxonomía entidad_acción consistente | Fase 2 | event-schemas.json | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-009 | Allowlist explícita, tipos, obligatoriedad y descripciones por evento | Fase 2 | event-schemas.json y plan | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-010 | Identificar sensibilidad y sanitización; excluir PHI incluso simulado | Fase 2 / briefing | plan y esquemas | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-011 | JSON validable consistente con Markdown | Fase 2 | event-schemas.json | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-012 | Justificar stream/batch por urgencia para cada evento | Fase 3 | telemetry-plan.md | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-013 | Documentar throttle/debounce, riesgos y exclusiones | Fase 3 | telemetry-plan.md | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-014 | Plan preciso implementable sin aclaraciones | Evaluación | telemetry-plan.md | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-015 | PR docs: telemetry design plan con recuentos, categorías y decisión difícil | Entrega | PR histórico | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |
| EX01-REQ-016 | Stock sólo mediante órdenes trazables; caducidad en Product; cinco eventos end-to-end al final de la serie | Briefing §§3/6 | dominio y productores | Demostrar literalmente el comportamiento descrito; EX-00 si aplica | Obligatorio |

## EX-02

| ID | Requisito | Sección | Entregable | Aceptación / dependencia | Carácter |
|---|---|---|---|---|---|
| EX02-REQ-001 | Plan y esquemas previamente aprobados | Precondición | SDD captura | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-002 | POST /telemetry/events en router propio acepta events y responde 200 received=N | Fase 1 | router.py | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-003 | Log cantidad y tipos, sin contenido sensible | Fase 1 | router.py | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-004 | Modelo Pydantic reutilizable refleja envelope completo | Fase 1 | schemas.py | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-005 | Backend declara TELEMETRY_ENDPOINT y frontend NEXT_PUBLIC_TELEMETRY_ENDPOINT configurable | Fases 1/2 | config y adaptadores | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-006 | Servicio central de cola en memoria; batch 10 segundos o 20 eventos | Fase 2 | telemetry-service.js | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-007 | Flush visibilitychange mediante sendBeacon | Fase 2 | telemetry-service.js | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-008 | Tres reintentos con backoff exponencial y descarte terminal sin bloqueo | Fase 2 | telemetry-service.js | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-009 | Generar UUID, sesión/login, usuario autenticado, timestamp captura, versión compartida y correlación automáticamente | Fase 2 | servicio/contexto | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-010 | Única track(eventType, properties); ningún fetch/axios de tracking disperso | Fase 2 | servicio/adaptadores | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-011 | Instrumentar las cinco métricas del briefing sin excepción | Fase 3 | productores inventario | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-012 | Piso técnico transversal errores, rendimiento y vistas principales | Fase 3 | adaptadores | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-013 | Eventos adicionales priorizados respetan plan/allowlist | Fase 3 | productores | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-014 | Ningún evento contiene email, nombre, contraseña o PHI | Evaluación | contratos/tests | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-015 | DevTools Network: lotes correctos y 200 | Fase 3 | evidencia browser | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-016 | PR feat: telemetry event capture con lista/componentes y captura DevTools | Entrega | PR histórico | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Obligatorio |
| EX02-REQ-017 | Web Vitals y autenticación en hooks, razón de fallo sin credenciales | Actividad adicional (opcional) | productores | Demostrar literalmente el comportamiento descrito; EX-01 si aplica | Opcional |

## EX-03

| ID | Requisito | Sección | Entregable | Aceptación / dependencia | Carácter |
|---|---|---|---|---|---|
| EX03-REQ-001 | Precondición servicio frontend funcional; sustitución transparente del stub | Precondición | servicio y router | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-002 | PostgreSQL sustituye Supabase, tabla telemetry_events de ocho columnas y tipos/defaults indicados | Fase 1 | models.py / 0014 | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-003 | Tres índices timestamp, event_type y GIN tags | Fase 1 | 0014 | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-004 | Eventos append-only sin UPDATE/DELETE | Fase 1 | repository.py | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-005 | Mapear timestamp, origen, tipo, nivel, valor, mensaje y properties allowlisted a tags | Fase 1 | mapping.py | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-006 | Documentar y preservar dimensiones de briefing y envelope opcional en tags | Fase 1 | mapping.py / plan | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-007 | Misma ruta y envelope crudo; aceptación parcial sin list[TelemetryEvent] en body | Fase 2 | router.py / storage_schemas.py | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-008 | Validar cada item mediante mismo modelo sin modificarlo; model_validate | Fase 2 | validation.py | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-009 | Rechazar inválidos individualmente; válidos del lote persisten | Fase 2 | storage.py | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-010 | Un único INSERT multirow en transacción por lote válido | Fase 2 | repository.py | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-011 | 200 received/stored/rejected después de commit; conteos exactos | Fase 2 | router.py | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-012 | Frontend no cambia una línea durante sustitución | Fase 2 / evaluación | historial | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-013 | E2E UI entrada, salida y evento técnico persistidos con timestamp/tags correctos | Fase 3 | QA browser / tests integración | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-014 | Lote manual mixto devuelve stored y rejected correctos | Fase 3 | HTTP integración | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |
| EX03-REQ-015 | PR feat: telemetry event storage con tabla cinco filas, mixto y confirmación frontend | Entrega | PR histórico | Demostrar literalmente el comportamiento descrito; EX-02 si aplica | Obligatorio |

## EX-04

| ID | Requisito | Sección | Entregable | Aceptación / dependencia | Carácter |
|---|---|---|---|---|---|
| EX04-REQ-001 | Precondición veinte eventos de actividad de backoffice, variedad y técnico | Precondición | dataset E2E | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-002 | services/telemetry/analysis.py contiene tres funciones independientes técnicas | Fase 1 | analysis.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-003 | Cada función recibe start_date/end_date sin ventana propia | Fase 1 | analysis.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-004 | SQL filtra event_type o IN y timestamp >= inicio, < fin UTC | Fase 1 | analysis.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-005 | Refinar tags en Pandas, descartar dimensión nula y aplicar filtros | Fase 1 | analysis.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-006 | pd.to_datetime utc=True antes de groupby temporal | Fase 1 | analysis.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-007 | groupby y count/sum/mean vectorizados, sin loops de cálculo | Fase 1 | analysis.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-008 | Funciones sin efectos secundarios devuelven reset_index/to_dict records JSON | Fase 1 | analysis.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-009 | Métricas con dimensión técnica, sin KPIs de negocio | Fase 1 | analysis.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-010 | GET /telemetry/report acepta fechas ISO opcionales y default now-7d / now UTC | Fase 2 | report.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-011 | Resolver ventana una sola vez y compartirla con todas las funciones | Fase 2 | report.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-012 | Respuesta period.from/to y metrics.events_per_day/error_rate_by_type más tercera métrica | Fase 2 | report.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-013 | Caché en memoria TTL 60s por ventana, sin recalcular cada request | Fase 2 | report.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |
| EX04-REQ-014 | Métrica adicional diaria fallos login / intentos con IN SQL | Actividad adicional (opcional) | analysis.py | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Opcional |
| EX04-REQ-015 | Dashboard técnico mínimo con periodo visible | Actividad adicional (opcional) | backoffice | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Opcional |
| EX04-REQ-016 | PR feat: telemetry report endpoint con métricas, preguntas y muestra real | Entrega | PR | Demostrar literalmente el comportamiento descrito; EX-03 si aplica | Obligatorio |

```mermaid
flowchart LR
  E1[EX01: plan y allowlists, cinco eventos de suministros] --> E2[EX02: track, cola 20/10, receptor stub]
  E2 --> E3[EX03: misma ruta, aceptación parcial, bulk PostgreSQL]
  E3 --> E4[EX04: análisis técnico Pandas y reporte con caché]
  E3 --> B[Consumidor futuro: cuatro KPIs de suministros]
  E1 --> B
```

EX03 sustituye sólo la no-persistencia y ACK del stub; EX04 añade lectura técnica y no elimina captura ni almacenamiento. PostgreSQL y TypeAdapter son desviaciones humanas autorizadas; Beacon se sustituyó por fetch keepalive/Bearer en captura, según plan histórico. Las métricas de negocio no sustituyen el reporte técnico. EX03 no incluye título original en el archivo aportado; no se inventa uno.
