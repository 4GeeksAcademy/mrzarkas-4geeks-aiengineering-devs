# Incremento iniciado — CLI y reintentos

2026-12-29. El usuario indicó «comienza» tras revisar el SDD: autoriza iniciar la implementación y satisface G0 para los cambios ordinarios del plan. No resuelve por sí mismo D2-05 ni los cambios protegidos de G2. La auditoría/documentación de la sesión anterior se conserva como baseline histórico; este informe registra el incremento posterior.

# # Implementado y verificado

- `data/pipelines/pipeline.py`: entrada fina que importa el paquete instalado, sin sys.path ni ETL duplicado.
- `healthcore_business_performance.cli`: solicitud durable/claim específico por run y país, flow existente, polling de propietario concurrente y éxito sólo con marker. Recuperación por --run-id, clave estable por operador/país/mes y clave explícita para otra corrida. Código0 publicación válida,1fallo crítico/Incomplete,2uso/configuración/periodo no válido,130interrupción. Espera local acotada a30minutos; no SLA nuevo. Sin carga implícita del.env raíz, sin sustituir credenciales ni Cloud, con guards existentes.
- `errors.is_transient_failure`: reconoce timeout/conexión/DBconnection_invalidated/SQLSTATE08xx,40001,40P01 a través de wrappers saneados. RuntimeError/ValueError/configuración/permisos arbitrarios no reintentables. Callback Prefect usa esa clasificación; presupuestos2retries y1/5s conservados.
- Dos fixtures existentes de fallos transitorios usan ahora TimeoutError/ConnectionError en lugar de RuntimeError genérico; sus expectativas de reintento se conservan. No se reducen aserciones de Parte3.
- README inglés/español del paquete explican comandos, requisitos y límites. Ningún endpoint/DTO/modelo/fórmula/migración/telemetría/frontend cambia.

La CLI requiere --country explícito mientras no exista configuración regional adicional aprobada. Selecciona por defecto el mes anterior UTC; el calendario sigue limitado2027, y la fecha actual2026 no se cambia ni se simula en uso normal. La recuperación de una solicitud ya existente verifica país/entorno/mes. El wrapper no se presenta como scheduler ni sustituye reporting-orchestrate.

# # Evidencia ejecutada

| Verificación | Resultado | Evidencia |
|---|---|---|
| Unitarias CLI/retry/métricas/calendario/boardpack/telemetryreport |60PASS,3deselected deliberados de integración; sin warnings | cli-retry-unit-tests.xml; venvPython3.12.11, noDB/.env ni pytestcache |
| PostgreSQL16.2nuevo + Prefect real + regresión Parte3 |69PASS,0fallos/skips;79.09s | cli-retry-integration-tests.xml; CLIparaUS/UK, replay/marker, subflows/pack y reporte técnico |
| `python data/pipelines/pipeline.py --country US --month-start 2027-02-01 --idempotency-key exact-root-cli` desde raíz |1PASS;11.28s;exit0 y4inputs canónicos | exact-cli-tests.xml; instalación normal de la rueda en la venv, sin ruta src ni variable especial del harness; relojQA explícito en sitecustomize fuera del producto; coste/cuentas SQL y telemetry_events antes/después iguales |
| Rueda central API y módulos nuevos |PASS | Hatchhooks con librerías ya cacheadas; rueda normal incluye cli/errors/orchestration; instalada offline/no-deps primero en target privado |
| CLI raíz contra rueda instalada: --help/sinpaís/fecha inválida/config ausente |PASS | exit0/2/2/2, sin conectar a datos compartidos |
| Entorno existente Python3.12.11 |PASS | Se reinstaló sólo healthcore-central-api0.1.0 desde la rueda ya verificada; ninguna dependencia nueva ni cambio de lock/pyproject. --help desde venv sin PYTHONPATHsrc pasa |
| AST/diff/protegidos |PASS | git diff --check; AST y hashes de fuente; CONTEXT/report/analysis/eventschemas/pyproject/lock/briefing intactos |

La primera comprobación44PASS produjo un warning de homePrefect no escribible fuera del workspace. Las verificaciones posteriores fijaron HOMEprivado temporal y pasaron sin warnings; ese primer resultado no se suma a60/69. La primera construcción carecía de trove_classifiers en el importpath; se usó su copia ya cacheada, sin instalar dependencia. El primer uvpip no podía crear cache fuera de raíces permitidas; se redirigió a cache temporal. No hubo rechazo del auto-review ni cambio de datos compartidos.

PostgreSQL se inició con binarios16.2ya disponibles, en cluster nuevo privado bajo tmp, usuario de pruebas y contraseña aleatoria fuera del repositorio, host127.0.0.1 y puerto libre. Se verificó SHOWdata_directory contra el directorio creado antes de migrar/sembrar cuatro bases sintéticas. Se aplicaron sólo migraciones existentes; ningún volumen/base/contendor compartido fue modificado. Las pruebas CLI crean además sus bases nuevas y las limpian mediante el helper que comprueba propiedad. El cluster propio se detiene al cerrar el incremento y sus archivos privados no se incorporan al repo.

# # Estado por requisito/tarea afectado

| Alcance | Estado actual |
|---|---|
| RES006/007 clasificación/retry task | COMPLIANT del incremento: predicates permanentes/transitorios y callback; retries existentes conservados |
| CLI001/002/004/005 | COMPLIANT del camino configurado: entrada instalada, código salida y prueba SQL/Prefect; variante uv run --project services/central-api --frozen --no-sync validada con --help desde raíz, usando el binario ya cacheado y evitando sincronización de dependencias |
| CLI003 sin argumentos/configregional | PARTIALLY COMPLIANT: mesprevioUTC; país explícito requerido, sin nueva configuración regional aprobada |
| CLI006 docs | COMPLIANT para este incremento; ampliación futura PIPELINE_DESIGN se mantiene pendiente |
| REG001/003/004 | COMPLIANT de la suite enfocada de este incremento: reporte técnico/subflows/boardpack; no suite completa1028nueva |
| T03 | Verificación runtime/rueda completada; configuración protegida G2pendiente |
| T07 | Clasificación completada; task opcional y diagnóstico durable pendientesG2 |
| T11 | CLI configurada implementada y validada; configuración de país por defecto pendiente |
| T08/T10 | PENDING_AUTHORIZATION: caché persistente y nueva metadata no implementadas |
| T02/T05caducidad | BLOCKED: ninguna fórmula modificada |
| T15aceptación total | NOT VERIFIED/BLOCKED: todavía no se cubren los91IDs por ejecución |

# # Pendiente de decisión y autorización

Se enviaron dos preguntas asíncronas, todavía sin respuesta al cierre:

1. D2-05: ratificar lotes distintos con equivalencia bajo unflag/lote/clínica/mes, o adoptar count de flags y evaluar cambio. La instrucción anterior exige resolver/aprobar la discrepancia antes de cambiar fórmula. No se infiere elección de «comienza».
2. G2: autorización concreta para persistencia de caché local regional y nueva tabla reporting.pipeline_execution_diagnostics mediante una nueva migración sólo en QAaislada. AGENTS protege almacenamiento/auditoría/configuración; no tocar.env, migraciones existentes ni entorno compartido.

El resto del SDD sigue vigente; no se reconstruyen funcionalidades ya conformes ni se deshabilita Parte3. No se crean commits/push/PR/deployments. Estado integral: **BLOCKED** hasta esas respuestas y los siguientes incrementos; el incremento ordinario CLI/retry tiene evidencia satisfactoria, sin atribuirle conformidad completa del ejercicio.


## Revisión posterior vigente —2026-12-30

Este contenido conserva el baseline/historia. La ratificación y autorización posterior cierran G1/G2; ver [conformidad vigente](current-compliance.md), [autorización](authorization-2026-12-30.md) y [revisión del incremento autorizado](resilience-delivery-review.md). Los estados anteriores no describen el runtime actual. Se mantiene la limitación de calendario2027 y el alcance exclusivamente sintético.
