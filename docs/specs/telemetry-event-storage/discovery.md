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

## Fase 0 — nueva inicialización del 2026-12-14

Este registro corresponde exclusivamente a la nueva solicitud de inicialización. Las secciones anteriores conservan la historia del 2026-12-09; sus estados, aprobaciones y resultados de pruebas no se atribuyen a esta ejecución. No se inicia discovery funcional, diseño ni implementación.

### Baseline y aislamiento

| Dato | Evidencia de esta ejecución |
| --- | --- |
| Fecha de inicio | 2026-12-14, Europe/Madrid |
| Rama inicial y base seleccionada | `main` |
| Nueva rama | `feature/telemetry-event-storage` |
| Commit exacto de origen | `3208eaaaad5c9708436ba554fe6f1502b9f2992d` |
| Rama principal remota | `origin/HEAD -> origin/main` |
| Working tree inicial | Limpio: cero cambios staged, unstaged o sin seguimiento; `git status --short --branch`: `## main...origin/main` |
| Worktrees iniciales | Uno, en la raíz del monorepo, sobre `main`; no se necesitó otro worktree |
| Comprobación del nombre | `git check-ref-format --branch feature/telemetry-event-storage` aceptado; ninguna convención aplicable exige camelCase |
| Ausencia previa | No existía localmente, en referencias remotas locales ni en la consulta viva `git ls-remote --heads origin` |
| Creación | `git switch -c feature/telemetry-event-storage main`; HEAD conservado y working tree limpio inmediatamente después |
| Manifiesto | [initialization-baseline-2026-12-14.json](initialization-baseline-2026-12-14.json): SHA-256 de los 733 archivos rastreados, referencias iniciales, contratos y prerrequisitos |

`main` es la base adecuada: contiene los prerrequisitos de medición, diseño y captura, y también la implementación histórica del almacenamiento. Su HEAD es el merge del PR #2 de `feature/telemetryEventStorage`; los commits anteriores incluyen esquema PostgreSQL, almacenamiento HTTP/sinks y validaciones. La nueva rama es distinta de la histórica y no la reutiliza. No quedan commits exclusivos de las ramas de telemetría inspeccionadas por integrar en esta base.

| Rama histórica | SHA del tip | Commits exclusivos rama / main | Ancestro de main |
| --- | --- | --- | --- |
| `features/measurement` | `af6f22ebda60038974ebcaaa417f6ff915d3f383` | 0 / 48 | Sí |
| `features/telemetryDesignPlan` | `f9b2d3e77744713ab907573ef1bb61a6bf504d42` | 0 / 38 | Sí |
| `feature/telemetryEventCapture` | `d5d8da4ebec02d9f8d2169236f56ee18def7da59` | 0 / 18 | Sí |
| `feature/telemetryEventStorage` | `42b73444711f6728a19df8a3ef9469aa3df196a6` | 0 / 1 | Sí |

Los tips remotos vivos coinciden con sus referencias locales y `main` remoto coincide con la base. Se ejecutaron las seis consultas Git exigidas: status, rama actual, ramas locales/remotas, worktrees, remotos e historial de diez commits; también diff staged/unstaged, referencias completas y comprobaciones de ascendencia/divergencia. La primera consulta remota falló por DNS del sandbox; con escalación de solo lectura pasó. La primera creación de rama fue impedida por permisos de `.git/index.lock`; con escalación para la operación expresamente autorizada pasó. No hubo rechazo del revisor automático ni bloqueo pendiente. No se ejecutaron fetch, pull, merge, rebase, cherry-pick, reset, eliminación, commit ni push.

### Contexto y restricciones aplicables

Se leyeron íntegramente, en el orden obligatorio, `CONTEXT.md`, `AGENTS.md`, `memory-bank/product-context.md`, `memory-bank/technology-stack.md` y `memory-bank/current-state.md`. Se consultaron los índices del Memory Bank y de Rules, `memory-bank/conventions.md`, las Rules siempre activas 01/07/09 y las Rules 02/08 para verificar su alcance. La búsqueda de `AGENTS.md` adicionales sólo encontró el de la raíz.

Se consultaron el README raíz, `docs/README.md`, `skills/README.md`, README de servicios/API e interfaces, SDD de diseño/captura y el expediente existente de almacenamiento, incluidos discovery, ADRs y estado de implementación. Los requisitos EARS y la secuencia SDD existentes conservan sus gates; esta fase sólo registra evidencia de inicialización. La revisión de entrega utiliza explícitamente `.agents/skills/validate-delivery/SKILL.md`, sin atribuir activación automática.

- HealthCore opera 12 clínicas, 9 US y 3 UK; HIPAA y UK GDPR son marcos distintos. Desarrollo sintético pre-MVP, sin aprobación de piloto/producción ni transferencia de datos sanitarios.
- Arquitectura actual verificada: API central FastAPI en `services/central-api`, web Next.js en `uis/website`, interfaces internas en `uis/backoffice`; Python/uv, JavaScript/pnpm y PostgreSQL/SQLAlchemy/asyncpg/Alembic existentes. No duplicar ni trasladar aplicaciones ni incorporar dependencias.
- `AGENTS.md` describe `frontend` como alternativa y ausencia de `uis/website`; el README actual y el árbol reflejan la restauración de noviembre. Memory Bank y SDD antiguos también contienen ubicaciones y capacidades históricas. Se registra la discrepancia sin modificar esas fuentes.
- ADR-001–005 existentes describen PostgreSQL local, TypeAdapter sobre la unión Pydantic, ACK `received`, reutilización del pool, almacenamiento común para HTTP/sinks y proyección mínima sin deduplicación automática. Son decisiones históricas; esta inicialización no concede nueva autorización de implementación.
- Frontend, modelos Pydantic originales, contratos, migraciones, autenticación, autorización, auditoría, conexiones, almacenamiento, infraestructura, CI/CD, secretos, `CONTEXT.md`, `memory-bank/**` y `.agents/rules/**` permanecen sin cambios.
- Las operaciones protegidas requieren aprobación expresa; la autorización actual permite la rama y este registro documental. No se ejecutan migraciones, pruebas que escriban datos, arranque de servicios ni cambios de configuración. Privacidad, retención y transferencias futuras requieren revisión de Cumplimiento/Gobierno del Dato dirigida por Claire Whitfield.

### Estado inicial de los contratos y prerrequisitos

Las tres copias de `event-schemas.json` / `event-contract.json` coinciden byte a byte: versión **1.3.0**, **39 tipos**, SHA-256 `7065d4703487f7478ffbc144421c728dcd883a8c9608339854cc4271f0aa248e`. Rutas y hashes completos figuran en el manifiesto. `schemas.py` conserva `TelemetryEvent` como unión discriminada y `TelemetryReceipt` con un único campo `received`. El receptor conserva `POST /telemetry/events`, Bearer/contexto firmado y ACK `{"received":N}`; la implementación integrada usa `EventIngress` separado, validación individual y `store_batch`.

Están presentes TelemetryService, productores, almacenamiento/repositorio y migración `0014_telemetry_events`. Su presencia basta para justificar esta base; no acredita disponibilidad de la base de datos ni una nueva validación funcional. Los resultados históricos de backend/browser/PostgreSQL no se reejecutaron en esta fase.

### Initialization Gate G0 y requisitos EARS

| Criterio G0 | Estado y evidencia |
| --- | --- |
| CONTEXT localizado y leído íntegramente | PASS, lectura de sesión |
| AGENTS localizado y leído íntegramente | PASS, lectura de sesión |
| Instrucciones adicionales identificadas | PASS, índices/Rules y búsqueda de AGENTS |
| Restricciones arquitectónicas comprendidas | PASS, contexto y discrepancias registradas arriba |
| Estado Git inspeccionado | PASS, consultas y manifiesto |
| Ramas de telemetría identificadas | PASS, cuatro ramas y ascendencia registradas |
| Rama base justificada | PASS, main integra captura y almacenamiento previo |
| Nueva rama creada correctamente | PASS, nombre libre local/remoto, HEAD idéntico |
| Baseline registrada | PASS, SHA y manifiesto de 733 archivos |
| Trabajo anterior preservado | PASS, hashes y referencias; historia documental conservada |
| Ningún archivo de aplicación modificado | PASS, sólo registro documental y manifiesto nuevos |

TEL-STO-INIT-001/002: contexto obligatorio disponible y leído, sin documento obligatorio ausente. TEL-STO-INIT-003: registro realizado en nueva rama dedicada. TEL-STO-INIT-004: árbol inicialmente limpio, conservación comprobada sin worktree adicional. TEL-STO-INIT-005: origen/SHA/status registrados antes de discovery funcional. TEL-STO-INIT-006: cambios limitados a evidencia documental; no hay nueva implementación ni aprobación inferida.

**Resultado: G0_PASSED.** Sin bloqueos de contexto, Git, dependencias de rama ni conflicto arquitectónico para esta inicialización. La auditoría funcional puede comenzar en una fase posterior con su alcance definido; superar G0 no autoriza implementar el proyecto.

## Auditoría funcional posterior — 2026-12-14

El desarrollador autorizó comenzar el discovery funcional tras conocer los pasos siguientes. Se revisó el núcleo integrado, contratos, sinks, consumidores y pruebas, sin modificar producto. Resultado y hallazgos: [functional-audit-2026-12-14.md](functional-audit-2026-12-14.md); evidencia de esta ejecución: [functional-audit-evidence-2026-12-14.json](functional-audit-evidence-2026-12-14.json).

207 pruebas Python superadas y dos integraciones omitidas por requerir PostgreSQL dedicado; 75 pruebas JS superadas. El núcleo ya existe y no requiere duplicación. La captura general Next tiene una limitación de origen reproducida en simulación de código; SQL/E2E/regresión completa no se revalidaron. Discovery completado para este alcance documental; revisión del SDD y plan aislado pendientes, sin nueva aprobación de implementación.

## Revisión SDD posterior — preparada el2026-12-15

La revisión autorizada actualiza spec/plan/tasks/matriz para la rama vigente, conserva los requisitos funcionales y distingue la implementación histórica de la revalidación pendiente. [Plan concreto de ejecución aislada](revalidation-plan-2026-12-15.md): recursos propios, migraciones/tests sólo sintéticos, resultados separados, E2E acotado y cleanup autorizado. AUD-01 queda fuera del alcance. Se confirmó por lectura disponibilidad de imágenes PostgreSQL/API/Next/proxy/QA, Node22 y Playwright/Chrome; no se crearon recursos ni se ejecutó SQL.

Checks documentales: enlaces, IDs/requisitos/tareas/criterios, JSON, diff, hash de preservación y refs de Git. Los728 archivos rastreados restantes siguen intactos; sólo cinco documentos históricos del expediente se modificaron, además de documentos nuevos. Aplicaciones, modelos, contratos, scripts QA, evidencias históricas y fuentes protegidas permanecen intactos; staging vacío. TEL-R01 termina para alcance documental, TEL-R02 espera autorización expresa de ejecución. No se atribuyen resultados SQL/E2E/full a esta revisión.

## Ejecución aislada autorizada — 2026-12-15

El desarrollador respondió «adelante» al plan concreto,incluyendo crear recursos temporales,migraciones/tests sintéticos y cleanup propio. [Informe actual](revalidation-report-2026-12-15.md),[resultados](revalidation-results-2026-12-15.json),[JUnit nuevo](revalidation-backend-tests-2026-12-15.xml): backend849sin fallos/errors/skips,Next73/tipos PASS,Chromein/out201 ylegacytécnico200,SQLindependiente dosmovimientos/saldo4/eventos exactos. La evidencia del14 con dos skips queda histórica, no se transforma en PASS; la nueva suite sí ejecutó integración real.

PostgreSQLnuevo en tmpfs,DB/red propias,puertosloopback yfuentesro,con IDs/labels guardados. Runtime no modificó archivos rastreados ni refs. Se retiraron cuatrocontainers ysu red,QAauto-retirado yrun_dirprivado eliminado tras exportar evidencia saneada; todos loscontainers previos conservaron IDs/nombres. AUD-01 permanece fuera de alcance,sin cambios frontend ni promoción a datos reales/producción. Se cierra la revisión final de entrega con el diff documental/evidencia autorizado,sin commits/push/PR.

## Parámetros de ejecución y pendientes — 2026-12-15

Se comprobó por lectura el entorno efectivo ysu correspondencia con containers,versiones,Composeperfiltest,metadataPostgreSQL yHTTP. [Informe de parámetros](execution-parameters-2026-12-15.md),[evidencia saneada](execution-parameters-2026-12-15.json): servicios operativos200/healthy,DBhead0014,config/keyrings concordantes. HostNode18/uvnoPATH no sustituyen losruntimesNode24/Python3.12/uv decontenedores. El servicioCompose test usa DBhabitual yno declara activacióntelemetría,no se ejecutó.

La configuración pública Next confirma AUD-01 en el stackhabitual. Se preparó [parche revisable](next-origin-proposal-2026-12-15.patch),sinaplicarlo: endpointrelativo exacto,resolución enorigen delnavegador,tests/documentación bilingüe. Fuentes temporales4testsNode+8casosconfig PASS ygitapplycheck PASS. El frontend/modelos/contratos/env siguen intactos; aplicación delparche yverificaciónNextreal requieren autorización concreta de la excepción de alcance. No commit/push/PR.

## Corrección Next autorizada y ejecutada — 2026-12-15

El desarrollador respondió «autorizo» aaplicar elparche yvalidarlo aisladamente. Se aplicaron lasocho rutas previstas,dos decomportamiento;Node78/Next78/tipos/build PASS,ChromeNextgeneral HTTP200 alorigen público ySQLconfirma sesión/navegación;legacy/inventario201/200 ySQLsaldo4 mantienencompatibilidad. [Informe](next-origin-fix-2026-12-15.md),[resultados](next-origin-fix-results-2026-12-15.json). Backend/modelos/JSON/env/infra/ref anteriores siguenintactos. Cinco containers,red,imagen ydirectorioprivado retirados,serviciospreviosconservados. AUD-01resuelto encódigo/QA;imagenhabitualtodavíapendientedeactivación. No commitGit,push oPR.

## Activación habitual autorizada — 2026-12-15

«Ejecuta1y2» autorizó preparar/revisar yactivar únicamenteNext endesarrollo. [Informe](next-activation-2026-12-15.md),[resultados](next-activation-results-2026-12-15.json): imagenruntime nueva revisada antesdeactivar,tagderecuperaciónretenido,dry-runsóloNext,upnodeps/nobuild/pullnever. IPNextnuevarequirióreloaddeNginxexistente,sinrecreación ni cambiosdeconfig. HTTP200/healthy,Chromeincidencias→catálogos ySQL4eventos;negociohead0014/conteosidénticos yAPI/DB/Qdrant/web/proxy/db-init IDs/imágenes/montajesconservados. Fuentes/.envintactos;probe/run_dirretirados;sincommit/push/PR ni aprobación deproducción.


## Estado después de la reconciliación — 2026-12-15

La auditoría separó ejerciciohistórico,SDDadaptado e incrementos posteriores. Elpropietario autorizóPostgreSQL ydespués «continua» a conservarreceived ycompletardocumentación/material. La ratificación actual se registra sinretrofecharaprobaciones; faltalaevidenciaindependientehistóricaADR-002 ynohayaceptaciónevaluador.

Seañadeelcontratodealmacenamientoatelemetry-plan.md,seconservanEARS/ADRsymaterialhistórico,ysepreparapropuestaconcretaparaPR#2ya fusionado. Frontendhistóricointacto;parcheNextposteriorautorizado. [Registro](delivery-reconciliation-2026-12-15.md),[propuesta](pr-update-proposal-2026-12-15.md),[revisión](delivery-review-2026-12-15.md). Nosemodificacódigo,contratos,migraciones,infra,secretos,MemoryBank/RulesniPRremoto.
