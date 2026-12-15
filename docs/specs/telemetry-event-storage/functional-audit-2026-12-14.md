# Auditoría funcional de Telemetry Event Storage

Fecha: 2026-12-14, Europe/Madrid. Rama: `feature/telemetry-event-storage`. Baseline: `3208eaaaad5c9708436ba554fe6f1502b9f2992d`. Gate previo: **G0_PASSED**, registrado en [discovery.md](discovery.md). Alcance autorizado: discovery y evidencia documental; ninguna modificación de producto, dependencia, infraestructura, configuración, migración ni dato compartido.

## Resultado

El almacenamiento ya está implementado en la API central e integrado en main. La auditoría no identifica necesidad de volver a construir tabla, mapping, repositorio o receptor. Las pruebas aisladas ejecutadas acreditan comportamiento HTTP y de servicio con dobles en memoria, mapping de 39 tipos y compatibilidad del módulo JavaScript. No sustituyen PostgreSQL real ni navegador/Next integrado.

Existe una limitación concreta de captura general Next: una configuración construida con el origen interno del servidor no coincide con el origen del navegador; el módulo rechaza conectar. Se reprodujo mediante simulación del código, sin red. La observación histórica en proxy real está documentada por la entrega anterior. No se corrigió el frontend.

**Discovery completado para el alcance acotado.** La revalidación integral del almacenamiento y su operación actual permanecen pendientes. Ningún resultado de esta auditoría concede aprobación de implementación, producción, tratamiento personal, retención o transferencias US/UK.

## Fuentes y método

Se volvieron a consultar el contexto obligatorio, índices y convenciones del Memory Bank, Rules siempre activas 01/07/09 y alcance de 02/03/08. Sólo existe el AGENTS de raíz. Se preservaron los dos cambios documentales de la fase 0. Git continúa en la nueva rama y sin staging.

Fuentes funcionales: SDD vigente [spec](spec.md), [plan](plan.md), ADRs y matriz histórica; código `services/central-api/app/telemetry/{schemas,storage_schemas,router,validation,mapping,models,repository,storage,storage_sink,server,diagnostic_producer}.py`; `app/db/session.py`, registro de modelos y migración0014; pruebas existentes; módulo JS de telemetría y proveedor/configuración Next; README actuales de API y telemetría; Compose y plantilla Nginx leídos, sin ejecutarlos ni modificarlos.

La solicitud adjunta aporta sólo Fase 0. Para contraste funcional se utiliza el SDD de almacenamiento que ya existe; no se inventan requisitos académicos adicionales ni se afirma aceptación del evaluador. Las aprobaciones históricas del SDD describen la entrega anterior, no una autorización nueva de cambios protegidos. La revisión actual conserva las discrepancias de documentación histórica sin modificar Memory Bank/Rules.

## Flujo verificado en código

| Etapa | Implementación observada | Evidencia y límite |
| --- | --- | --- |
| Captura navegador | Módulo compartido, envelope inmutable, cola acotada, contexto firmado, 5 tipos públicos más 2 diagnósticos internos | 75 pruebas Node; no browser real |
| Ingress HTTP | Stream máximo48KiB; EventIngress cerrado, 1–20 elementos crudos; Bearer y contexto/identidad/región/entorno | Pruebas HTTP ASGI, sin sockets ni DB |
| Validación individual | TypeAdapter de la unión original; límite2KiB por raw; versión/extras/fechas/no finitos inválidos se rechazan | Pruebas Python; schemas.py permanece intacto |
| Autorización del lote | Sólo productores frontend permitidos; mismatch de un evento válido causa403 antes de insertar | Pruebas de lote mixto, cero escrituras en doble |
| Mapping | 39 allowlists explícitas; UTC, service=backoffice, level=info, message=NULL; Decimal sólo timing | 39 casos por tipo y casos negativos |
| Minimización | No persiste userId/sessionId; metadata eventId/schemaVersion; requestId sólo en canal interno | Pruebas mapping; seudónimos de recurso no equivalen a anonimato |
| Inserción | Un INSERT PostgreSQL VALUES con todas las filas; SessionLocal existente y transacción propia | Compilación SQL y dobles de ciclo transaccional; sin SQL real nuevo |
| Confirmación | Resultado recibido/almacenado/rechazado después de salir del commit; HTTP ACK sólo received | Tres escenarios5/0,3/2,0/4 y fallo/cancelación |
| Sin válidos | Resultado N/0/N sin sesión de escritura | Prueba con SessionLocal ausente |
| Error DB | StorageUnavailable saneado; HTTP503/no-store sin éxito ni parámetros SQL | Pruebas de conexión/ejecución/commit simulados |
| Sinks internos | stub_sink y diagnostic_sink delegan a receive_internal→store_batch; allowlists por canal | Pruebas existentes con persistencia en memoria |
| Colas servidor | Scope/jurisdicción separados, 20/10s, 200eventos/256KiB, un intento1s; errores no recursivos | Pruebas de cola/diagnósticos; no garantía durable |
| Esquema | Modelo y migración0014: 8 columnas, UUID/TIMESTAMPTZ/NUMERIC/JSONB, CHECKlevel, 3 índices más PK | Inspección de declaraciones; catálogo PostgreSQL actual pendiente |

Catálogo y mapping: **39/39**. Canales declarados: **24 tipos servidor**, **2 diagnósticos**, **5 tipos navegador**. Los ocho restantes no tienen canal actual: `alert_triggered`, `notification_delivery_completed`, `job_run_completed`, `appointment_period_aggregated`, `billing_period_aggregated`, `experience_period_aggregated`, `workforce_period_aggregated`, `clinical_workload_aggregated`. Esta comparación de conjuntos acredita admisión declarada, no cobertura completa de cada ruta/productor. Coincide con el backlog histórico31/8; persistir eventos no crea las fuentes ausentes.

## Contraste con criterios del SDD existente

| Criterio | Resultado de esta auditoría | Validación pendiente |
| --- | --- | --- |
| AC-STO-01 baseline/rama | VERIFICADO, baseline y nueva rama preservadas | TEL-GIT-001 histórico nombra otra rama; registrar regla de esta ejecución en revisión SDD |
| AC-STO-02 tabla/defaults/índices | OBSERVADO en modelo/migración; evidencia SQL histórica disponible | Inspección real de PostgreSQL aislado actual |
| AC-STO-03 tres lotes y contadores | REVALIDADO con doble, ACK5/5/4 y filas en memoria5/3/0 | Conteo de filas PostgreSQL reales |
| AC-STO-04 envelope/seguridad | REVALIDADO en pruebas ASGI | Contextos clínicos contra DB aislada |
| AC-STO-05 bulk/rollback/commit | REVALIDADO en compilación/dobles, no éxito previo a commit | Fallo/transacción/conexión reales |
| AC-STO-06 mapping/minimización | REVALIDADO para39 tipos y negativos | Persistencia NUMERIC/JSONB/TZ real |
| AC-STO-07 inmutabilidad/permisos | Ausencia de rutas mutables REVALIDADA; QA histórica insert-only | Rol runtime actual frente a migrator/owner |
| AC-STO-08 frontend/modelos/contratos | INTACTOS; ACK y parity Node REVALIDADOS | Módulo real por HTTP y navegador integrados |
| AC-STO-09 E2E inventario/técnico | Sólo EVIDENCIA HISTÓRICA, no ejecución nueva | UI→negocio→sink→SQL observado independientemente |
| AC-STO-10 regresión completa | NO REVALIDADO; suite enfocada207+2skip y Node75 | Suite completa en entorno aislado, incluyendo integración obligatoria |
| AC-STO-11 documentación/estados | AUDITORÍA DOCUMENTADA; límites y evidencia separados | Revisión de entrega documental y revisión posterior del SDD |

No se transforma OBSERVADO/EVIDENCIA HISTÓRICA en VERIFIED de runtime. Los dos skips son explícitos y no permiten declarar AC-STO-10 satisfecho de nuevo.

## Hallazgos y disposiciones

| ID | Clasificación | Evidencia | Acción siguiente propuesta |
| --- | --- | --- | --- |
| AUD-01 | Limitación funcional de Next | config GET deriva endpoint de request.url; provider conecta window.location.origin; servicio exige igualdad de origen; simulación rechaza0.0.0.0:3100 versus localhost:3001 sin fetch | Evaluar alcance separado de frontend; cualquier cambio requiere autorización expresa y altera su preservación exigida |
| AUD-02 | Verificación pendiente | PostgreSQL/E2E/regresión completa históricos, no reejecutados | Preparar plan de pruebas sintéticas aisladas para revisión; no usar volumen compartido |
| AUD-03 | Discrepancia documental | TEL-GIT-001 especifica feature/telemetryEventStorage; nueva solicitud exige feature/telemetry-event-storage; README telemetría conserva encabezados1.2.0 y recepción no durable | Añadir contexto vigente en SDD preservando historia; README dentro de frontend requiere alcance autorizado aparte |
| AUD-04 | Límite aceptado por SDD | Sin UNIQUE/UPSERT; retry tras commit con respuesta perdida puede duplicar filas; shutdown/saturación/timeout pierden eventos | Mantenerlo explícito; idempotencia/outbox sería nuevo requisito y diseño, no reparación implícita |
| AUD-05 | Gate de operación real | Runtime/migrator/owner no separados por esta tarea; retención y revisión real de Claire no acreditadas | Mantener desarrollo sintético; solicitar revisión competente antes de uso real, sin modificar roles/políticas |
| AUD-06 | Backlog fuera de almacenamiento | Ocho contratos sin canales/productores actuales y fuentes de negocio no integradas | Conservar fuera del alcance; definir proyectos futuros si se solicitan |

No se detectó en las pruebas ejecutadas una regresión del núcleo de almacenamiento que justifique implementar nuevamente el módulo. AUD-01 es una limitación previa independiente del bulk storage; AUD-02/05 son pendientes de evidencia/gobernanza, AUD-04/06 son exclusiones explícitas, no defectos nuevos confirmados.

## Reproducción de AUD-01

Se importó el código real de `src/app/telemetry/config.json/route.ts` en Node, retirando sólo la anotación TypeScript `request: Request`, sin escribir fuentes. GET recibió un Request sintético `http://0.0.0.0:3100/next/telemetry/config.json` con APP_ENVIRONMENT=test y TELEMETRY_ENABLED=true en el proceso de prueba.

El endpoint devuelto fue `http://0.0.0.0:3100/telemetry/events`. Se pasó esa configuración al `createTelemetryService` real y se llamó `connect('http://localhost:3001', token_sintético)` con spy de fetch: **false**, **0 llamadas de red**. Es una simulación de la causa en código; no se afirma haber arrancado Next/Nginx ni observado hoy su request.url. El antecedente real está en [implementation-status.md](implementation-status.md), sección de limitaciones del proxy.

La plantilla Nginx ya publica `/telemetry/events` y `/telemetry/context`; Next tiene basePath `/next`. Por eso la revisión futura debe distinguir origen público y origen interno, sin inventar otra ruta de API ni confiar indiscriminadamente en headers de cliente. No se elige todavía solución de implementación.

## Validación ejecutada e aislamiento

[functional-audit-evidence-2026-12-14.json](functional-audit-evidence-2026-12-14.json) registra conjuntos, ejecución y simulación. Python3.12.11, pytest8.4.2, Pydantic2.13.5 y SQLAlchemy2.1.1 ya instalados. No se usó uv sync porque uv no estaba en PATH; se ejecutó directamente el intérprete existente sin instalar ni actualizar nada.

Pruebas Python: proceso hijo con entorno limpio (PATH, PYTHONDONTWRITEBYTECODE=1, APP_ENVIRONMENT=test, DATABASE_URL vacío, RAG_ENABLED=false, TELEMETRY_ENABLED=false), cwd `/private/tmp`, `python -B -m pytest -c <repo>/services/central-api/pyproject.toml -p no:cacheprovider -q` y rutas absolutas de los nueve archivos enumerados en el JSON. Así Settings no lee la .env privada de raíz; no se abre DB y no se arranca lifespan salvo la integración que se omite por guard. Las fixtures HTTP usan ASGITransport y persistencia en memoria. **207 passed, 2 skipped, 1.22s, exit0**.

Los skips son `test_shared_postgresql_contexts_and_server_producer` de test_telemetry_shared.py y `test_real_api_lifecycle_uses_independent_diagnostic_sink` de test_telemetry_diagnostics.py: ambos exigen una DATABASE_URL terminada en `/telemetry_validation`. No se fabricó conexión para evitarlos.

Node: `node --test uis/backoffice/operational-incidents/telemetry/tests/*.test.mjs`, Node18.20.3, **75 passed, 0 failed/skipped, 819.358416ms, exit0**. Son pruebas existentes con fetch simulado; Node18 no sustituye el build/QA de Node24 usado por las aplicaciones.

Checks adicionales: paridad de contratos1.3.0, igualdad de mapping/catálogo, canales24/2/5 y tipos restantes; simulación AUD-01; hashes de preservación; Git/status/diff. No se ejecutaron migraciones, PostgreSQL nuevo, roles, Compose, navegador, suite completa ni llamadas a servicios externos.

## Propuesta para la revisión siguiente del SDD

1. Mantener TEL-STO-001–010 y ADRs del núcleo ya implementado; no reabrirlos por existir una rama nueva.
2. Registrar que la rama efectiva de esta ejecución es feature/telemetry-event-storage, según TEL-STO-INIT-003 de la solicitud nueva, conservando la referencia histórica.
3. Definir un plan de revalidación aislada para AC-STO-02/05/07/09/10, con entorno/operaciones concretas y aprobación de cualquier creación, eliminación o cambio protegido antes de ejecutar.
4. Resolver si AUD-01 permanece como limitación fuera del hito o se abre un alcance específico de frontend con criterios de origen público, contexto/ACK conservados y E2E. La autorización de discovery no lo incluye.
5. Conservar explícitos los gates de gobierno, pérdidas/duplicados y productores ausentes; no introducir retención, idempotencia ni fuentes nuevas por inferencia.

La siguiente entrega autorizable es la revisión documental del SDD y del plan de validación. Cualquier propuesta de código se presentará como un diff/alcance concreto para aprobación final conforme a AGENTS y TEL-STO-INIT-006.
