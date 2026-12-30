# PLAN — Business Performance Pipeline · Parte 3

## 1. Resumen ejecutivo

Evolucionar `main@48e2fa8`, sin reconstruir el pipeline. Tres hijos reales, cache, publicación, CLI y reporting ya existen. La Parte 3 solicitada añade pruebas raíz sobre tasks KPI distintas y una vista Next.js, además de hacer explícito el paso de resultados entre hijos. El pack Markdown histórico se conserva y no satisface por sí solo el dashboard. Estado: **READY WITH CONDITIONS** para revisión del SDD sintético; aprobación de implementación, proxy protegido y QA aislada pendientes.

## 2. Baseline técnico y funcional

[Discovery y reconciliación](reconciliation-report.md) fija Git, rutas, contratos, cuatro KPI y discrepancias. Diseño Parte1 `1e419e4`, subflows `71e9def`, board pack `e1eeb7e`, traslado `6f4c9c1`, resiliencia/CLI `684d9f5`, manual UTC `3ed7728`, PR9/10/11 integradas. XML histórico de cierre: 1086 casos, cero fallos/errores/skips; inspeccionado, no reejecutado. El árbol tracked estaba limpio; briefing no rastreado intacto. Rama SDD `feature/business-performance-pipeline-production` desde48e2fa8; origin/main local igual, remoto vivo no verificado. No pull/fetch/merge automático.

## 3. Arquitectura actual

ETL único en `data/pipelines/business_performance/src/healthcore_business_performance`. PostgreSQL conserva requests, controles, inputs/output, metadata, locks y marker. Prefect local3.9.5 coordina business_performance_flow y tres subflows UUID; tasks extract/transform/load. El cálculo puro `calculate_metrics(snapshot)` produce los cuatro KPI; un único cálculo cacheable cubre todos. CLI raíz delega al paquete instalado de central-api. HTTP central-api app/reporting lee pack completo US/UK y expone estado/disparo/polling. Next.js16/React19/TypeScript bajo `/next`; sin página reporting ni allowlist reporting en proxy/snapshot de frontend.

## 4. Arquitectura objetivo

```mermaid
flowchart TD
  subgraph TECH[Telemetría técnica protegida]
    ING[Captura e ingesta existentes] --> TE[(PostgreSQL telemetry_events)]
    TE --> AN[app/telemetry/analysis.py]
    AN --> TR[GET /telemetry/report]
  end
  subgraph PG[PostgreSQL existente]
    DOM[(reference_clinic / reference_jurisdiction / inventory_movement / inventory_lot)]
    CT[(inventory_threshold_transition / telemetry_supply_outbox / telemetry_ingestion)]
    SRC[(reporting.source_controls / telemetry_source_closure)]
    CP[(reporting inputs / outputs / requests / executions / locks)]
    DEST[(reporting.monthly_clinic_supply_performance)]
    MARK[(pipeline_publications / monthly_publication_state / lineage)]
  end
  CLI[python data/pipelines/pipeline.py] --> MAIN[business_performance_flow: coordinador]
  MAIN --> EXT[extract_subflow]
  TE -->|SELECT únicamente| EXT
  DOM -->|verificación RO| EXT
  CT -->|verificación RO| EXT
  SRC --> EXT
  EXT -->|conteo validado + UUID| TRANS[transform_subflow]
  EXT --> CP
  TRANS --> COST[supply_cost_per_clinic_task]
  TRANS --> CONS[supply_consumption_volume_task]
  TRANS --> STOCK[critical_stockout_frequency_task]
  TRANS --> EXP[expiry_risk_count_task]
  COST --> PACK[Pack validado / cache regional existente]
  CONS --> PACK
  STOCK --> PACK
  EXP --> PACK
  PACK --> CP
  TRANS -->|referencia UUID de output| LOAD[load_subflow]
  CP --> LOAD
  LOAD -->|transacción atómica| DEST
  LOAD --> MARK
  MARK -->|confirmación durable| MAIN
  DEST --> REP[services/central-api/app/reporting: GET mensual]
  MARK --> REP
  REP --> PROXY[Proxy existente: único GET autorizado]
  PROXY --> DASH[uis/backoffice/src/app/reporting/page.tsx · /next/reporting]
```

Diagrama objetivo conceptual: tasks KPI se componen vía `.fn` dentro del cálculo cacheable, no cuatro serializaciones de eventos a Prefect. Los tres hijos ETL siguen siendo runs reales; no se exige que cada helper puro genere un run. El sistema técnico queda separado y no recibe escrituras del ETL. Confirmar nombres SQL exactos con modelos durante F00/F01, no crear tablas por el diagrama.

## 5. Decisiones arquitectónicas

- **D3-A1 existente:** PostgreSQL sustituye Supabase sólo para persistencia relacional exigida; no equivalencia de Auth/Realtime/Storage gestionados. ADR001 de telemetría y U§6.1; sin proveedor nuevo.
- **D3-A2 existente:** paquete data y módulo central reporting, sin otro servidor ni traslado a data/process. data/raw/process/eval mantienen responsabilidades de datasets/evidencias, no nuevos ETL.
- **D3-A3 propuesta reversible:** tipar retornos existentes y añadir `expected_records_processed: int | None = None` como keyword opcional al subflow de transformación; no cambiar outputs ni firma de tasks ETL UUID. Padre pasa conteo y después referencia UUID. Mantener nombres registrados históricos y añadir nombres específicos de supplies para nuevas tasks; no renombrar contratos existentes por preferencia.
- **D3-A4 propuesta:** separar preparación/validación, cuatro helpers de cálculo y finalización/hash. `calculate_metrics(snapshot)` sigue componiendo helpers puros. `kpi_tasks.py` envuelve esos mismos helpers con cuatro decoradores @task y `.fn` testeable. El callback del cálculo cacheable compone las cuatro `.fn` tras preparación única y finaliza el mismo pack. Sin duplicar fórmulas, sin repetir cálculo completo cuatro veces ni alterar la identidad de negocio. No añadir inyección/registro de calculadoras ni capa de servicios genérica.
- **D3-A5 propuesta protegida D3-01:** habilitar sólo GET mensual en proxy y actualizar contrato/tipos del frontend; requiere permiso explícito antes de editar. Sin habilitación genérica de `/reporting`, writes ni endpoints de control en la vista.
- **D3-A6 existente:** lectura mensual direction/compliance con US+UK; demás roles no ganan read. Next SessionProvider y bearer actuales; backend decide. No modificar auth.
- **D3-A7 existente:** mantener cache TTL1h, retries/timeouts/leases y evaluación opcional; no nuevas mejoras seleccionadas ni dependencias visuales.

D3-02 exige revisar interfaces internas; D3-03 exige QA preparada; D3-04 separa gobierno real. Estas propuestas no se convierten en aprobaciones por estar en PLAN.

## 6. Componentes afectados

Futuro: `orchestration.py` adaptación limitada; `metrics.py` separación sin cambio matemático; nuevo `kpi_tasks.py`; pruebas raíz `tests/pipelines/{conftest.py,test_pipeline.py}` y pruebas de integración existentes sólo donde cambian trazas. UI página reporting/AppShell/componentes y pruebas. Proxy/snapshot/generated.ts sólo con permiso D3-01. Documentación futura PIPELINE_DESIGN, PIPELINE_PRODUCTION_REPORT y README inglés/español de componentes afectados. CLI raíz, extraction/transformation/publication se preservan; corregir sólo defectos confirmados y autorizados. Ahora sólo este expediente SDD.

## 7. Componentes protegidos

CONTEXT, briefing, memory-bank/**, .agents/rules/**, env/secretos, CI/infra/configuración, autenticación/autorización/auditoría/conexiones/almacenamiento y migraciones existentes requieren autorización expresa. Además telemetry_events, analysis.py, ingesta/schemas/captura/dashboard técnico no se modifican en este hito. No DDL/índices ni UPDATE/DELETE de telemetría; no cambios de negocio/fuentes/pacientes. Proxy es una conexión/control protegido: D3-01 se aprueba antes de F05-02. Si el refactor requiere otro cambio protegido, registrar causa/alternativas e interrumpir sólo esa tarea, no editar por inferencia.

## 8. Contratos entre subflows

Contratos actuales reutilizados; propuesta compatible con consumidores directos. `UUID` identifica request durable, entorno/país/mes y checkpoints, no transmite payload ni DSN. Una invocación independiente necesita request y controles previos; transformación necesita snapshot; carga output completo y lease/fence vigente. Independiente no significa sin prerrequisitos de datos.

| Subflow / responsabilidad | Inputs y tipos | Outputs y tipos | Dependencias / efectos | Errores | Reintentos / caché | Validación independiente |
|---|---|---|---|---|---|---|
| extract_subflow / hechos mensuales de suministros | run_id: UUID | int de records_processed; State Failed con resultado Incomplete si se incumple calidad | Request, control, adapters RO; persiste snapshot e inputs en reporting | SOURCE_INCOMPLETE, BACKFILL_CONTROL_MISSING, extracción indisponible | Subflow retries0; task retries2 con1/5s sólo transitorios, timeout60s; NO_CACHE/persist_result false | PG privado con control/eventos, snapshot/hash/count y fuente idéntica |
| transform_subflow / cuatro KPI | run_id: UUID; **propuesto** keyword expected_records_processed: int\|None=None | str UUID de run con output durable validado; State Failed/Incomplete | Snapshot; comparar conteo si keyword presente; helpers/wrappers .fn; cache del cálculo; staging/output sólo reporting | MetricsInvalid seguro, SOURCE_OR_WINDOW_CONFLICT, transformación indisponible | Subflow0; task2/1s5s,30s; checkpoint no cacheado; cálculo regional TTL1h con validación/corrupción actuales | `.fn` unitarias sin IO; hijo real con snapshot/PG en integración |
| load_subflow / publicar reporte | run_id: UUID validado desde resultado anterior | int rows_loaded confirmado; State Failed/Incomplete | Output completo, request/lease/fence/source freshness; transacción destino/marker/lineage | PublicationConflict, SOURCE_OR_WINDOW_CONFLICT, publicación indisponible | Subflow0; task2/1s5s,60s; NO_CACHE; resolver ACK ambiguo vía marker | Output preparado y PG privado; marker/unique/rollback/replay/fence |

El padre conserva su `run_id: UUID` y outcome dict/state actual. Secuencia: recibir int extracción → pasar keyword a transform → convertir/validar str UUID de transform, verificar igualdad con request → pasar ese UUID a load → exigir marker. Conteo se valida contra referencia durable, no como nueva fuente de negocio. No compartir datasets globales; ContextVars existentes acotan contexto de ejecución y se resetean en finally. No cambiar retorno público de estado ni introducir dataclasses/DTO innecesarios.

Errores críticos: inspección de estados hijos; Incomplete sólo códigos conocidos; transitorios siguen política tipada; retries de padres no multiplican presupuestos. `return_state=True` actual se permite sólo con inspección y propagación, nunca como éxito silencioso. Evaluación opcional sigue task existente con estado inspeccionado, retry1/timeout10s; no nuevo subflow sin justificación. Un resultado optionalFailed no elimina marker ni cambia Completed público.

## 9. Estrategia de transformación

Preservar validación de snapshot/cobertura/country/calendario/hash/modelo1.4, dedup por identidad/clave semántica y conflicto, Decimal preciso, límites y cuatro fórmulas. Preparación única genera hechos canónicos verificados; cuatro helpers implementan coste, consumo/departamentos, episodios y lotes. Decoradores wraps independientes; pruebas `.fn` comprueban cada cálculo sin servidor. Mantener funciones directas y output_hash/versions si el comportamiento no cambia; un cambio de versión técnica de cache debe invalidar sólo resultados incompatibles de forma aprobada, no reinterpretar KPIs. No enviar eventos como parámetros Prefect ni cachear inputs crudos.

Nulos/invalidación son errores, no ceros. Vacío sólo cero con controles completos positivos. Ventana UTC half-open; eventos fuera de período/naive/scope incorrecto fallan; dedup idéntico no incrementa. No denominadores ni división por cero en estos cuatro KPI. No reconstruir eventos históricos incompletos ni tratar ledger/outbox como cobertura suficiente.

## 10. Estrategia de persistencia

Reusar tablas reporting y diez columnas del briefing, UNIQUE clínica-mes y migración0024 existente. Linaje, ejecuciones, checkpoints y diagnósticos aparte; head0026 ya existe. No cambios de esquema planificados. Staging completo por run y publicación atómica con locks/fencing/marker/freshness actuales. Replay conserva fila/UUID/valores; nueva request no crea duplicados de negocio. Cancelación/error conserva snapshot/output recuperables y última publicación válida. Comparar dataset íntegro y hashes, no sólo conteos. Caso1412/847 corresponde a inputs, no a red de1412clínicas. Fuente SELECT RO; privilegio técnico efectivo se comprueba en QA, no se presume por el SQL.

## 11. Estrategia de testing

- **Unitarias nuevas:** archivo literal raíz, cuatro tasks distintas `.fn`, fixtures fijas en memoria y blockers de IO. No PostgreSQL/APIs/containers/Prefect server/credenciales/env. Un conftest local añade rutas de API/data para imports sin duplicar pyproject o depender de conftest de integración. Preparación de imports forma parte de la prueba, no de instalar dependencias.
- **Matemáticas:** 10.25+20.50=30.75USD; UK7.50GBP; dos consumos cantidades9/1→2 y departamentos1+1; dos episodios distintos→2 con copias sin incremento; dos lotes→2 y bandera canónica repetida→1. Expected constantes calculadas manualmente. Inputs/docstring/ID/KPI justificados.
- **Defensivas:** vacío con/sin cobertura, campos/nulos/NaN/tipos/fecha/scope/hash inválidos, duplicados/conflictos y límites; mantener error seguro. No inventar fallback.
- **Integración:** hijos reales Prefect con request/snapshot/output y PostgreSQL aislado; marker/atomicidad/retry/ACK ambiguo/fence/cancelación/cache cross-process; suites existentes con cambios mínimos de asserts de interfaces.
- **Contrato:** backend OpenAPI/DTO exactos sin delta; UI snapshot/tipos coherentes, proxy allowlist positiva y negativa, códigos y permisos vigentes.
- **Regresión:** servicios existentes, técnica telemetría, board pack, CLI/cache/revisiones/publicación/worker. Conteos históricos no se suman ni se usan como prueba nueva.
- **E2E/smoke:** CLI→SQL→GET mensual→pantalla de12clínicas9US/3UK con fuente sintética persistida, autorización y período/valores; screenshot real del test. Smoke no sustituye esta cadena.

## 12. Estrategia de dashboard

Ruta fuente `src/app/reporting/page.tsx`, URL efectiva `/next/reporting`; Link usa `/reporting` y Next aplica basePath. Reusar SessionProvider, cliente request, AppShell y componentes de UI. D3-01 limita proxy a GET mensual exacto y query month_start existente; preserva bearer, host upstream, timeout, no-store y errores. No backend nuevo, DB browser, recálculo JS ni métricas de /telemetry/report.

Tabla accesible por clínica/país con cuatro encabezados exactos del briefing y unidades; mostrar USD/GBP separados y período del response. Selector de mes no afirma que sea el período publicado. `clinic_id` visible como identificación, sin fabricar nombres comerciales; catálogo de display sólo si ya disponible autorizado. No exponer department como si estuviera en DTO: la reconciliación interna se preserva, el contrato público es clínica-mes. Formatear valores sin sumas/FX o reenviar montos calculados. Datos de ejemplo sólo fixtures de tests; producción funcional del prototipo lee PG persistido.

Estados loading,404sin publicación,503incompleto/no disponible,422mes inválido,401reconectar,403denegado y[]sin filas; cero real sólo valor devuelto válido. AbortController y sesión/mes coherentes, sin datos de sesión anterior. Permisos backend direction/compliance y scopesUS+UK; enlace visible es ayuda de navegación, nunca autoridad. Sin botones de ejecución manual/status como ampliación no pedida. No nuevas dependencias de gráficos: tabla suficiente. UI no muestra UUID de run/stack/hash/SQL/Prefect.

## 13. Estrategia de CLI

Conservar `data/pipelines/pipeline.py`, __main__, cli.main/flags/BPP_COUNTRY y código0/1/2/130. Comando exigido raíz:

```sh
python -m pytest tests/pipelines/test_pipeline.py
python data/pipelines/pipeline.py
```

Primer comando sólo unitarias; segundo requiere entorno Python3.12 existente con paquete actual instalado, APP_ENVIRONMENT=test/development, configuración privada regional y PG loopback aislado, controles de cobertura y settings Prefect privados. No leer ni editar .env. Comando sin flags usa BPP_COUNTRY y mes anterior UTC real; validar con SQL/HTTP de misma publicación. Complemento uv existente:

```sh
uv run --project services/central-api --frozen --no-sync python -m pytest tests/pipelines/test_pipeline.py
uv run --project services/central-api --frozen --no-sync python data/pipelines/pipeline.py --country US --month-start 2027-08-01
```

No sustituye comandos literales. Refrescar paquete propio tras refactor sólo en fase autorizada, según README, sin nuevas dependencias. Manual UTC fuera2027 ya soportado por cierre; calendario/scheduler avanzado2027 no se amplía. Sin infraestructura aislada disponible: BLOCKED/NOT_VERIFIED, no mock de carga ni éxito por importación.

## 14. Implementación incremental

F00 discovery completado documentalmente; no remediar capacidades existentes. F01 aprobar interfaces y permiso concreto del proxy. F02 adaptar hijos/tasks/coordinador y preservar comportamiento. F03 cuatro pruebas KPI/defensa/comando literal. F04 CLI/PG/idempotencia. F05 contrato/proxy/página/render/estados/permisos/E2E. F06 sólo revisión de mejoras previas, conservar existentes. F07 regresión, informe/evidencias/docs y entrega autorizada. [Tasks](tasks.md) descompone cada fase y dependencias/paralelismo; no iniciar ahora.

## 15. Riesgos y bloqueos

| ID / requisito | Causa e impacto | Alternativas y recomendación | Estado / dependencia |
|---|---|---|---|
| D3-01 SEC-003/DASH-001 | Proxy deniega reporting; sin habilitación dashboard no llega a API | Único GET mensual en proxy existente (recomendado); BFF específica con idénticos controles también protegida; no acceso directo inseguro | Aprobación futura explícita antesF05-02/GATE01 |
| D3-02 ARCH-002/FLOW-002/TRF-001 | Inputs/retornos actuales no explicitan paso de resultados; task cacheable única | Keywords opcionales +4helpers/wrappers, sin cambiar HTTP/outputs (recomendado); DTOs nuevos innecesarios | Revisión de diseño futura |
| D3-03 CLI-001/LOAD-002 | Cluster histórico detenido; integración actual no ejecutada | QA PostgreSQL propia aislada con datos sintéticos; ninguna escritura en DB compartida | Preparación futura; GATE04/05 |
| D3-04 SEC-004 | Gobernanza real/retención/legal cross-country pendientes | Mantener prototipo sintético; Claire/Gobierno del Dato antes de uso real | Fuera del permiso de producción |
| R3-05 REG-001/OBS-002 | Refactor puede alterar hash/cache/retry/cancelación | Golden equivalence y suites actuales, sin multiplicar retries ni cachear carga | Verificación tras código |
| R3-06 BASE-002 | origin/main es referencia local; briefing untracked | No incluir briefing, verificar remoto sólo al preparar Git; no pull sobre cambios locales | Limitación documentada |
| R3-07 DASH-002 | Decimal backend exacto, JSON JS número para presentación | No calcular/agregar/roundtrip financiero UI; formato coherente y pruebas de valores | Sin fórmula nueva |

No bloqueos P0 de definición de KPI sintético; caducidad ya ratificada. Dependencias de autorización/QA impiden declarar implementación completada. Ninguna revisión histórica de inventario concede permiso a este pipeline.

## 16. Rollback

No rollback de infraestructura/datos actuales durante SDD. Futuro refactor incremental reversible por diff/commits autorizados; conservar CLI/interfaces y última publicación válida. Si pruebas fallan, no publicar ni avanzar gate. Cambios UI pueden retirarse mediante revisión del incremento propio autorizado; no reset --hard, clean ni borrar archivos por inferencia. No modificar migraciones existentes ni fuente para revertir. QA se limpia sólo con propiedad/autorización demostradas, conforme a A; si limpieza bloqueada, documentar y solicitar acción manual sin eludir auto-review.

## 17. Quality Gates

Todas las asociaciones de requisitos están enumeradas en RTM. La aprobación humana no se sustituye por validación estática. Estados presentes: GATE00 documental PASS; GATE01 PENDING_APPROVAL;02…06 NOT_VERIFIED;07 PASS sólo documentación, parte funcional NOT_VERIFIED.

| Gate / requisitos asociados | Entrada y dependencias | Salida | Evidencia necesaria | Bloqueos / validable |
|---|---|---|---|---|
| GATE-00 baseline / BASE001–003 | Contexto, briefing, Git, código, XML accesibles; F00-01/02 | Baseline reconciliado y dependencias identificadas, no afirmar ejecución actual | reconciliation-report y RTM; commits/casing/hashes/XML | Remoto vivo limita sincronización, no discovery; validable SDD |
| GATE-01 contratos / ARCH001–002,FLOW005,SEC003 | GATE00; F01-01/F05-01 | Diseño revisado y aprobado; D3-01 autorización explícita del proxy | Firma propuesta, consumidores, aprobación documentada | Pendiente aprobación; SDD sólo diseño, no PASS humano |
| GATE-02 orquestación / FLOW001–004,EXT001–002,TRF001,OBS001–002 | GATE01; F02-01…04 | Tres hijos/contratos/paso/error/metadata y cache preservados | Prefect real, snapshots/output/hash equivalentes, pruebas | Código y QA pendientes; tras implementación |
| GATE-03 unitarias / TRF002–006,TEST001–004 | GATE01 y F02-02; F03-01…07 | Cuatro tasks distintas probadas sin infra; comando literal exit0 | JUnit unitario y oráculos manuales/IO blocker | Archivo nuevo no existe aún; tras implementación |
| GATE-04 CLI/PG / LOAD001–003,CLI001–002 | GATE02/03; F04-01/02 | CLI completo con marker, SQL correcto/idempotente y códigos | Comando literal, aislamiento, SQL/hash/rollback/HTTP de la misma publicación | QA no preparada; tras implementación |
| GATE-05 reporting/UI / REP001–002,DASH001–005,SEC002 | GATE04 y D3-01; F05-01…06 | Vista funcional4/4, período, estados y permisos | Contrato backend/snapshot, proxy tests, E2E SQL→GET→captura | Proxy permiso/página/QA pendientes; tras implementación |
| GATE-06 regresión / SEC001/004,REG001,OBS003 | GATE02…05; F06-01/F07-01 | Protegidos intactos, regresión pasa, opcional evaluada sin false success | Diff/hash, RO/DDL checks, suites y scan | Gobierno real sólo si uso real; tras implementación |
| GATE-07 entrega / DEL001–003 | Gates anteriores para runtime; F07-02/03; SDD actualF07-04 | Informe/RTM/docs/evidencias y review completos; Git sólo con permiso | validate-delivery, inventario exhaustivo, report real y aprobaciones Git | SDD validable ahora; runtime y operaciones Git pendientes |

## 18. Definition of Done y evidencias

SDD: spec/plan/tasks, discovery, matrices4/4 y todos los33criterios, gates/riesgos/decisiones y review documental verificados; sólo expediente nuevo. Implementación: todosP0/P1 y gates obligatorios pasan, tests unit/integration/E2E sin skips obligatorios, CLI completo, PG persistido, UI4/4, regresión/controles intactos, docs/trazabilidad/evidencia verificables y revisión del desarrollador. No equivale a piloto/producción ni aprobación regulatoria.

**Estructura futura**, no archivo generado ahora: `data/pipelines/PIPELINE_PRODUCTION_REPORT.md`:

1. Alcance, baseline/commit y configuración sintética sin secretos.
2. Evidencias observadas con ID, fecha, comando/cwd/exit y referencia artefacto.
3. Tabla por requisito: resultado esperado, real, método, evidencia y estado.
4. Unitarias por cada task/KPI y casos defensivos/matemáticos.
5. Integración por hijo, secuencia/estado/duración/count/run correlacionado.
6. CLI exacto y SQL de destino/marker/idempotencia, aislamiento comprobado.
7. Ejemplo real HTTP mensual y errores/permisos/OpenAPI.
8. Captura dashboard real desde API/PG y cobertura4/4/12clínicas9/3.
9. Regresión, hashes/diff de protegidos y ausencia secretos/PHI.
10. Quality Gates y trazabilidad final.
11. Validaciones pendientes NOT_VERIFIED/BLOCKED, limitaciones, riesgos y decisiones.
12. Entrega Git/PR autorizada, referencias y recomendaciones.

Los artefactos futuros se conservan en expediente o data/eval conforme a README; no dumps/credenciales/logs de eventos personales. Cada evidencia debe contener esperado/real separados; screenshots con datos sintéticos y sin tokens. XML1086 histórico se cita fechado, no se copia como test actual. Ningún log/SQL/captura fabricado en SDD.

## 19. Estrategia Git y Pull Request

Rama propuesta ya creada para documentación; tracked baseline limpio, briefing excluido. Antes de código/entrega futura comprobar de nuevo estado y remoto, preservar cambios locales, no merge automático. Partes1/2 ya integradas: base main48e2fa8, sin duplicar PR9/10/11. Usar commits incrementales revisables conforme Rule07. Reservar mensaje exigido para incremento coordinador coherente y probado, sin concentrar todas responsabilidades en él:

`feat: refactor business performance pipeline into subflows, add unit tests, and add reporting dashboard`

Si el evaluador exige que ese único commit contenga todo, resolver explícitamente con el desarrollador antes de apartarse del historial incremental. El diff total de PR incluye pipeline.py existente preservado (no cambio ficticio sólo para que aparezca en diff), nuevo tests/pipelines/test_pipeline.py, página backoffice, módulos/subflows modificados, documentación/SDD y evidencias permitidas. Distinguir archivos presentes en árbol comprometido de archivos realmente modificados.

Preparar cuerpo PR: objetivo y antes/después; arquitectura tres hijos y paso de referencias; cuatro KPI exactos; tests/comandos/resultados; CLI/SQL/PG/marker; captura dashboard/permisos; telemetría protegida; cache/evaluación ya existentes y opcionales nuevas sólo si autorizadas; límites sintéticos/QA/gobernanza; instrucciones de validación. Revisar staging completo y validate-delivery antes de solicitar permiso final de commit, push y creación PR. URL sólo tras creación autorizada; comunicación al tech lead requiere instrucción explícita, no envío por herramientas en esta fase. No merge automático; main sólo después de aprobación PR y autorización aplicable. Esta sesión no crea commit, push o PR.

## Implementación posterior autorizada — estado vigente

El propietario indicó «adlante» tras este SDD. Los estados anteriores conservan
la fase documental. La implementación sintética y sus validaciones terminanPASS;
ver [estado vigente](implementation-status.md), [RTM real](implementation-traceability.md)
y [informe](../../../data/pipelines/PIPELINE_PRODUCTION_REPORT.md).
No commits/push/PR/producción autorizados.
