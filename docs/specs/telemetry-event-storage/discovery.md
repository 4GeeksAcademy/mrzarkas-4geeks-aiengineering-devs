# Telemetry Event Storage — Discovery

Fecha: 2026-12-09 (Europe/Madrid). Alcance de esta ejecución: discovery y SDD exclusivamente. No se implementa persistencia ni se autoriza piloto/producción.

## Git Baseline & Branch Readiness

| Registro | Evidencia observada |
|---|---|
| Rama de origen | `main` |
| Rama de trabajo | `feature/telemetryEventStorage`, creada en esta ejecución |
| SHA de baseline | `5b7f17b90b9437cb40fa9ac2a5d1cc8f087952d1` |
| `origin/main` tras fetch | Mismo SHA; divergencia `0 0` |
| Cambios preexistentes | Ninguno staged, unstaged ni sin seguimiento |
| Rama de almacenamiento previa | No existía localmente ni en las referencias remotas actualizadas |
| Diseño anterior | `features/telemetryDesignPlan`, SHA `f9b2d3e77744713ab907573ef1bb61a6bf504d42`, ancestro de main |
| Captura anterior | `feature/telemetryEventCapture`, SHA `d5d8da4ebec02d9f8d2169236f56ee18def7da59`, ancestro de main |
| Dependencias pendientes de integración | Ninguna de las dos fases anteriores |
| Readiness Git | **READY** |
| Readiness del ejercicio | **READY_WITH_CONDITIONS**; ver condiciones inferiores |

Se comprobó historial y contenido, sin depender sólo de mensajes de merge ni descartar squash merges como posibilidad. Aquí ambos tips son ancestros efectivos. Los documentos evolucionaron después del diseño inicial; no se exige identidad con su versión histórica. Las tres copias del contrato vigente son iguales. `git fetch origin` necesitó escalación por protección de `.git/FETCH_HEAD`; después pasó. `git pull --ff-only origin main` informó `Already up to date`. Main ya era la rama activa. Sólo después se ejecutó `git switch -c feature/telemetryEventStorage`. No se hicieron merges, cherry-picks, commits, push ni modificaciones de ramas anteriores.

### Componentes obligatorios presentes en main

| Elemento | Ubicación verificada | Estado |
|---|---|---|
| Plan y catálogo | `docs/telemetry/telemetry-plan.md` | Documentado; contiene cronología y propuestas |
| SDD de diseño | `docs/telemetry/{specs,plan,tasks,traceability-matrix}.md` | Documentado |
| JSON Schema | `docs/telemetry/event-schemas.json` | Contrato 1.3.0, 39 tipos, 14 con jurisdiction nullable |
| Modelo Pydantic | `services/central-api/app/telemetry/schemas.py` | Unión discriminada `TelemetryEvent`, modelos estrictos `EVENT_MODELS` |
| TelemetryService | `uis/backoffice/operational-incidents/telemetry/telemetry-service.js` | `createTelemetryService`, compartido por interfaces existentes |
| Receptor | `services/central-api/app/telemetry/router.py` | POST `/telemetry/events`, autenticado, ACK 200; sin almacenamiento |
| Productores internos | `app/telemetry/server.py`, `diagnostic_producer.py` y productores de dominio | Colas/sinks internos sin persistencia de eventos |
| Tests/configuración | `services/central-api/tests/test_telemetry*.py`, tests Node, `core/config.py`, Compose y rutas Next | Presentes; activación opt-in |

## Arquitectura encontrada

La API central está en `services/central-api`, la web pública en `uis/website` y el backoffice en `uis/backoffice`. No existen `backend/`, `frontend/` ni `specs/` en la raíz actual. La restauración está documentada en `docs/specs/monorepo-architecture-restoration`. Se conserva la separación de web pública e interfaces internas.

PostgreSQL 16 está declarado en `docker-compose.yaml`. La persistencia usa SQLAlchemy async, asyncpg, `app/db/session.py` (`engine`, `SessionLocal`, `get_session`), y Base en `app/db/base.py`. Alembic registra modelos mediante `app/db/models/__init__.py`. Hay migraciones 0001–0013, con head documental `0013_inventory_flows`. Existen tablas de negocio, auditoría, estado de umbrales y seguimiento de flujos de inventario; no existe un modelo/migración `telemetry_events`. La declaración de Compose no demuestra que el servicio esté disponible ahora. No se arrancó Compose, no se leyó `.env` y no se conectó una DB compartida.

El HTTP ingress valida `TelemetryBatch.events: list[TelemetryEvent]`, 1–20 eventos, cuerpo máximo 48 KiB; un evento inválido invalida el lote. El receptor conserva Bearer, contexto firmado `X-Telemetry-Context`, comparación de usuario/sesión/entorno/jurisdicción, revalidación clínica, admisión por productor, CORS local y errores saneados/no-store. Admite cinco tipos técnicos públicos y dos diagnósticos frontend bajo condiciones específicas. No admite hechos de inventario afirmados por navegador.

Los movimientos in/out/adjust confirmados generan eventos en servidor. `ServerQueue` entrega a `stub_sink`; los diagnósticos API usan `diagnostic_sink`. Ambos sinks sólo validan y registran conteos/tipos. La cola interna agrupa por scope y jurisdicción, máximo 20 y48 KiB; timeout de sink 1 s. Reemplazar sólo el HTTP stub no persiste entradas/salidas de inventario. Se necesita conectar los sinks internos existentes al mismo servicio de almacenamiento, sin nuevas rutas ni workers y sin alterar triggers.

## Evidencia ejecutada en esta sesión

| Verificación | Resultado |
|---|---|
| Tests Python de receptor/contexto | 78 passed, 0 skips, 1.36s |
| Tests Node de TelemetryService/runtime/vitals | 75 passed, 0 skipped, 0 failed |
| Módulo real JS → stub FastAPI por HTTP loopback | Context 200, events 200, ACK `{"received":2}`; session_started/navigation_viewed; recibidos 2, rechazados 0, reintentos 0, cola/vuelo 0 |
| Paridad de JSON contracts | Las tres copias idénticas, versión 1.3.0 |
| Versiones instaladas/lock | Python 3.12.11; FastAPI 0.141.1, Pydantic 2.13.5, SQLAlchemy 2.1.1, asyncpg 0.31.0, Alembic 1.20.0, pytest 8.4.2, httpx 0.28.1 |

El harness HTTP usó configuración/claves efímeras sintéticas en memoria, no `.env`, DB deshabilitada y lifespan deshabilitado para no activar tareas ajenas. El servidor loopback terminó. El primer intento fue bloqueado por sandbox de sockets; posteriormente el harness tenía `application=backoffice`, valor ajeno al enum, y falló su aserción mientras el módulo rechazaba correctamente ese evento. Corregir sólo el harness a `management` produjo PASS. No son fallos corregidos en producto. Véase [evidencia reproducible](evidence.md).

No se ejecutaron Chrome/Next real, movimientos de inventario, migraciones, pruebas PostgreSQL del nuevo almacenamiento ni regresión completa. Los resultados históricos de otros hitos no se atribuyen a esta ejecución.

## Discrepancias, decisiones y bloqueos resueltos

1. `TelemetryEvent` no es una clase BaseModel y no ofrece `model_validate`. Modificarlo está prohibido. El desarrollador autorizó explícitamente en esta sesión revisar TEL-STO-002 para `TypeAdapter(TelemetryEvent).validate_python(raw)`; no duplicar modelos.
2. El frontend exige exactamente una clave en el ACK. Añadir `stored/rejected` provoca reintentos con el mismo eventId. El desarrollador autorizó revisar TEL-STO-005 para conservar ACK `received`; los tres contadores serán internos y verificables mediante pruebas. [ADR-002](adrs.md) registra el cambio sobre el requisito literal académico.
3. Los campos eventId/sessionId/userId/schemaVersion/requestId son requeridos por el envelope de cada evento; algunos admiten null. No son campos opcionales del lote. No añadir campos ni relajar la versión.
4. El catálogo no incluye `level`, `service` ni `message`. El mapping usará constantes/defaults autorizados; únicamente `frontend_timing_measured.properties.value` se proyectará a `value`, conservando otras magnitudes en tags.
5. `empresa-BRIEFING.md` no se encontró por nombre ni otro archivo equivalente; `CONTEXT.md` contiene el briefing real. No inventar un segundo dominio.
6. No se encontró ADK en dependencias instaladas/lock/manifiestos, ni contrato publicado aplicable en las rutas de aplicación/paquetes/documentación inspeccionadas. La infraestructura existente cubre conexión, transacciones y migraciones. ADK opcional ausente no bloquea el ejercicio; no instalarlo sin contrato verificado y autorización.
7. Memory Bank y README históricos afirman ausencia de apps o rutas backend/frontend anteriores; `telemetry-plan.md` mantiene cabeceras1.2.0 e inventario PLANNED. Código, JSON 1.3.0 y expediente de captura posterior acreditan arquitectura restaurada e inventario implementado. Se registra discrepancia, sin modificar fuentes protegidas.

## Readiness y siguiente paso

**GO_WITH_CONDITIONS** para revisar/aprobar este SDD y preparar implementación local sintética. Condiciones: autorización expresa del SDD y sus rutas protegidas de persistencia; entorno PostgreSQL de pruebas aislado demostrado; confirmar conexión de los sinks internos dentro del alcance; revisión de Cumplimiento/Gobierno del Dato antes de activar tratamiento personal, retención o transferencias. No hay aprobación real de Claire en esta entrega. Ningún gate equivale a producción.

Primera tarea implementable tras autorización: **TEL-T02-01**, adaptador de validación/mapping puro. T00/T01 ya aportan evidencia del baseline, no de almacenamiento funcional. Si se mantiene el prompt original sin las revisiones autorizadas, el resultado sería BLOCKED, no READY.
