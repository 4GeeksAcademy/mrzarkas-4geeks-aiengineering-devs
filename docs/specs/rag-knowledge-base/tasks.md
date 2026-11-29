# HealthCore — Hito 7: RAG & Knowledge Base — Tareas

## Cierre vigente del ejercicio — 2026-11-29

**Hito 7 educativo terminado; F09/G09 PASS.** El usuario registra la aceptación
humana final y declara que el modo oscuro **no aplica**. Evidencia:
[aceptación humana final](human-final-acceptance.md) y
[validate-delivery final](final-delivery-review.md).
Implementación integrada y publicada en `main` mediante merge `ca3ecab`, con
ocho commits funcionales conservados. No se creó PR para el RAG; se utilizó el
merge directo expresamente solicitado. No implica autorización de producción.

Este cierre prevalece sobre todos los estados anteriores de este documento,
incluidos los encabezados históricos que dicen «vigente», «pendiente» o
«BLOCKED». Se conservan para trazabilidad; no describen el estado final actual.


## Autorización de commits — 2026-11-29

El usuario autoriza commits locales segmentados porfuncionalidad. Revisión
[commit-review.md](commit-review.md):PASS para este alcance,con38/64pruebas de
instantáneas intermedias,759API distintos y73UI. Se mantienen fuera secretos,
CA local,pointer ylocks runtime. Las referencias anteriores «sincommits» son
históricas previas aesta petición;no se autorizan push/PR ni se atribuye sign-off
final delhito. Temaoscuro yaceptación humana posterior siguen pendientes.


## Arranque local vigente — 2026-11-29

Última petición autoriza configuración yarranque local conRAG mediante
`podman compose up -d`. Ejecutado yvalidado:puertos8080/3000/3001,RAGtrue,
índice existente14/1024,reutilización devolúmenes yconsultaUI→modelos realPASS.
Compilaciones serializadas porOOM inicial deVM2GB. [Evidencia vigente](default-compose-start.md).
Esta autorización local sustituye estados anteriores de «no activado»,pero
no concede sign-off humano delhito,producción,commit,push niPR.


## Revisión técnica final — 2026-11-29

F00–F08 verificadas; revisión técnica final y matriz60REQ en
[delivery-review.md](delivery-review.md). G07 incluye revisión humana con las dos
lagunas previstas,Documento A y exactamente24h; no se inventan hechos nuevos.
G09 permanece **BLOCKED sólo para cierre humano final**: no existe sign-off del
hito. Revisión técnica no equivale a G09PASS,commit/PR ni aprobación de producción.
Los estados de discovery,fallos y gates pendientes anteriores son históricos.


## Estado vigente — F08 completada, 2026-11-29

Revisión humana recibida: [human-answer-review.md](human-answer-review.md).
El usuario consideró correctas las respuestas y señaló la falta de evidencia
para Documento A y exactamente24h. Ambos son casos negativos previstos: se
conserva abstención,sin inventar políticas ni atribuir aprobación nueva.
G07 PASS con esas observaciones; no es sign-off humano del hito ni Cumplimiento.

F08/G08 PASS: [diseño](../../rag/rag-design.md),README bilingües del paquete/API/UI,
configuración local no secreta medida y comandos/enlaces verificados.64tests
offline PASS; Qdrant read-only revalidado14puntos/dim1024/umbral0.42578167,
sin llamadas a modelos ni indexación. RAG_ENABLED=false permanece por defecto;
cuatro variables originales intactas. La revisión F09 se registra por separado;
G09 no cerrado sin sign-off humano. Commit/push/PR/deploy siguen excluidos.

Esta actualización prevalece sobre estados históricos siguientes; no borra la
evidencia de los bloqueos originales ni convierte aprobaciones pendientes en dadas.


## Estado vigente de implementación — 2026-11-28

SDD y ejecución educativa autorizados por el usuario y HC-RAG-COMPLIANCE-001.
Las tablas de estado inicial y revisiones documentales anteriores que siguen
son históricas; el estado de implementación vigente es éste y el informe de
[ejecución](implementation-status.md).

| Fase/gate | Resultado vigente |
|---|---|
| F00/G00 | PASS: discovery y autorización educativa interna, sin aprobación ficticia de Claire. |
| F01/G01 | PASS: cuatro fuentes intactas y 14 unidades completas (3/4/4/3). |
| F02/G02 | PASS: Qdrant 1.16.2 aislado, 1024/Cosine, 14 puntos; repeat sin embeddings, query key sin escritura. |
| F03/G03 | PASS: admisión, recuperación y gold congelado; calibración separada. |
| F04/G04 | PASS: cinco funciones, composición 1+1, citas y abstención generativa. |
| F05/G05 | PASS: POST /knowledge/query, contratos y permisos; 42 tests API/auth/status finales. |
| F06/G06 | PASS: build Node24, types/check, 73 tests y navegador/Axe en cuatro anchos. |
| F07 | Medición técnica PASS: Recall@3 8/8 = 1.00; 13 respuestas revisadas por agente. G07 pendiente de revisión humana de hechos críticos exigida por RAG-T07-03. |
| F08/G08 | Pendiente; no se avanza a documentación final con G07 pendiente. |
| F09/G09 | Pendiente: telemetría corregida con autorización adicional,759 tests API distintos PASS en configuraciones aisladas. Cierre BLOCKED por revisión humana/F08/sign-off pendientes; sin commits/PR. |

Umbral congelado desde calibración independiente: 0.42578167. El .env conserva
sus cuatro valores originales y RAG_ENABLED=false; las consultas reales de QA
usaron overrides educativos aislados. No se habilita un piloto/producción.


## Estado vigente — decisión HC-RAG-COMPLIANCE-001

SDD y ejecución por fases aprobados. La [decisión educativa](educational-scope-authorization.md)
del responsable del proyecto aporta la autorización de admisión/proveedores
exigida por RAG-T00-05 para este ejercicio. No existe revisión externa de
Claire Whitfield: es un personaje ficticio. No se certifica cumplimiento ni
se autoriza PHI/piloto/producción. Se conservan todas las PRECONDITION,
dependencias, gates técnicos y validaciones de seguridad.

RAG-T00-01/02/03: PASS, discovery revalidado en esta sesión.
RAG-T00-04: PASS para discovery; configuración privada, protocolo/rutas,
identidad del gateway y acceso efectivo de ambos modelos verificados;
dimensión 1024 medida. Límites máximos ausentes/null, por medir/verificar en
sus fases, sin afirmar tests de configuración runtime aún no implementados.
RAG-T00-05: PASS para autorización educativa; dependencias verificadas,
admisión/proveedor/permisos no ambiguos dentro del alcance aprobado.
G00 PASS, F01 autorizada, sin anticipar fases posteriores. Estado y pruebas en
[implementation-status.md](implementation-status.md).

Esta actualización prevalece sobre los estados iniciales e informes históricos
que siguen debajo; no convierte tareas no ejecutadas en completadas.

F01 / RAG-T01-01/02/03: PASS, 14 unidades completas (3/4/4/3), manifiesto
sin indexar y 11 pruebas offline superadas; fuentes originales intactas.
G01 habilita F02; packaging inicial mínimo se adelantó para poder validar el
parser, sin anticipar indexación ni API/UI. Evidencia en implementation-status.

F02: Qdrant 1.16.2 real con 14 puntos, dimensión 1024/Cosine; repetición
estable sin embeddings adicionales y clave de lectura sin escritura (403).
35 pruebas offline y build/import de imagen superados; originales intactos.
Evidencia de ejecución en implementation-status e index-validation.json.

F03: recuperación normalizada, cutoff inclusivo, fallos/estado y admisión
restrictiva implementados. Harness y gold congelado de 8 preguntas (2 por
documento), calibración separada 8 positivas/4 negativas. 50 pruebas offline
superadas; umbral final y Recall reales aún pendientes de F07. G03 habilita F04.

F04: cinco funciones públicas separadas, 1+1 en query, generación JSON
fundamentada/citas verificadas y abstención generativa sin contexto. 57 pruebas
offline PASS, incluida retirada de respuesta si cambian fuentes durante el LLM.
Probe real educativo valida JSON y bound operativo de 512 tokens (no máximo
del proveedor), 1.386 s. G04 habilita API; no se acredita producción.

Fecha2026-11-28. **Todas las tareas futuras empiezan Pendiente**;SDD pendiente de aprobación. Las lecturas/auditoría de esta elaboración son evidencia de discovery documental, no marcan implementaciones futuras completas. Sólo se crean estos tres SDD; no se modifican fuentes originales/código/config/secretos ni se instala/indexa/hacecommit/push/PR.

Documentos: [spec.md](spec.md), [plan.md](plan.md). Fuentes/corpus hash y evidencia del checkout en spec§4/7. Rama observada feature/rag-knowledge-base, HEAD09cc3ac, fuentes académicas verificadas. Cada tarea exige lectura completa inicial de CONTEXT y verificación de hash por operación; ante cambio, releer y detener paso incompatible.


## Actualización de configuración de modelos — instrucción S5

Se deben utilizar las cuatro variables ya definidas en .env: LLM_API_URL y LLM_API_KEY para el servicio común; EMBEDDING_MODEL para embed en indexación y consulta; LLM_MODEL para generate_answer. Se verificaron presencia, valores no vacíos, modelos distintos y URL HTTP(S) válida sin divulgar valores ni efectuar llamadas. La selección/configuración está decidida; las tareas siguen Pendiente respecto a implementación y validación efectiva del proveedor. .env no se modifica ni sus valores se copian a estos documentos, fixtures o frontend.

No introducir selectores/credenciales alternativos de modelos ni fallback a ejemplos del syllabus. Las credenciales de Qdrant query/index siguen siendo independientes y pendientes, junto a dimensiones, versiones y umbrales que deberán medirse.

## Convenciones y evidencia

PRECONDITION: CONTEXT.md reviewed and validated.

El gate anterior aparece en cada tarea. También se requieren gates de plan§11 y autorizaciones concretas antes de alterar archivos protegidos/dependencias/API/storage/infra. La columna archivos afectados es una previsión, no autorización automática. No avanzar con B01–B04 críticos abiertos; valores B05 se miden en la fase correspondiente. No inventar estados DONE o resultados de test.

Cada RAG-TEST-nnn implementa el caso de aceptación del RAG-REQ-nnn; no significa que se ejecutó. Unit/mocks offline, servicios/modelos reales sólo sandboxautorizado. Evidencia de cierre mínima: context hash/HEAD/fuentes, diffscope, comando/exit/resultados, artifacthash y aprobación gate; no screenshots/traces con claves ni patientdata.

## Secuencia y puntos de control

| Fase | Gate entrada → salida | Estado inicial |
|---|---|---|
| 00 — Context & Discovery | Autorización documental/discovery → G00 | Pendiente |
| 01 — Knowledge Corpus | G00 → G01 | Pendiente |
| 02 — Embeddings & Qdrant | G01 → G02 | Pendiente |
| 03 — Retrieval | G02 → G03 | Pendiente |
| 04 — Generation | G03 → G04 | Pendiente |
| 05 — FastAPI | G04 → G05 | Pendiente |
| 06 — Backoffice UI | G05 → G06 | Pendiente |
| 07 — Evaluation | G06 → G07 | Pendiente |
| 08 — Documentation | G07 → G08 | Pendiente |
| 09 — Validation & Delivery | G08 → G09 | Pendiente |

## Fase 00 — Context & Discovery

### RAG-T00-01 — Contexto y baseline

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Fijar la revisión verificable antes de nueva acción. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-015](spec.md#rag-req-015), [RAG-REQ-060](spec.md#rag-req-060) |
| Archivos afectados previstos | CONTEXT.md y fuentes obligatorias sólo lectura; docs/specs/rag-knowledge-base/*.md |
| Dependencias | Ninguna tarea previa; gate de contexto obligatorio. |
| Pasos de implementación | Leer contexto completo y Rules; registrar SHA/HEAD/branch/status; verificar SHA antes de cada operación y releer si cambia. |
| Criterios de aceptación | Hash actual y alcance conservado; ningún archivo protegido modificado; baseline de esta especificación identificado. |
| Pruebas necesarias | RAG-TEST-015, RAG-TEST-060; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T00-02 — Procedencia e integridad de fuentes

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Cerrar la autoridad educativa de los cuatro documentos. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-001](spec.md#rag-req-001), [RAG-REQ-014](spec.md#rag-req-014), [RAG-REQ-018](spec.md#rag-req-018), [RAG-REQ-057](spec.md#rag-req-057) |
| Archivos afectados previstos | docs/company-knowledge-base/*.md sólo lectura; fuentes del syllabus; futuro manifiesto |
| Dependencias | RAG-T00-01 |
| Pasos de implementación | Leer todos los originales, briefing y Hito7; comparar bytes; documentar discrepancias del briefing/procedimientos y casos indefinidos. |
| Criterios de aceptación | Cuatro hashes iguales a originales; fuente académica/pin registrados; sin afirmar implementación clínica ni aprobación real. |
| Pruebas necesarias | RAG-TEST-001, RAG-TEST-014, RAG-TEST-018, RAG-TEST-057; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T00-03 — Auditoría de reutilización y compatibilidad

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Confirmar paquete/API/UI reales sin duplicación. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-035](spec.md#rag-req-035), [RAG-REQ-039](spec.md#rag-req-039), [RAG-REQ-049](spec.md#rag-req-049), [RAG-REQ-056](spec.md#rag-req-056), [RAG-REQ-059](spec.md#rag-req-059) |
| Archivos afectados previstos | services/central-api/app/, pyproject.toml, Dockerfile; uis/backoffice/src/, contracts/; data/; docker-compose.yaml sólo lectura |
| Dependencias | RAG-T00-02 |
| Pasos de implementación | Inventariar routers/auth/proxy/session/UI/tests; revisar packaging, Docker y timeouts; buscar RAG existente y restricciones de folders. |
| Criterios de aceptación | Matriz de reutilización revisada; 41 paths/48 operaciones y ausencia de pipeline constatada; adaptación de POST-read y connect probe identificada. |
| Pruebas necesarias | RAG-TEST-035, RAG-TEST-039, RAG-TEST-049, RAG-TEST-056, RAG-TEST-059; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T00-04 — Configuración .env y verificación de perfiles

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Reutilizar y validar los modelos y el acceso existentes en .env, sin elegir sustitutos ni crear nuevas claves. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-025](spec.md#rag-req-025), [RAG-REQ-046](spec.md#rag-req-046), [RAG-REQ-052](spec.md#rag-req-052) |
| Archivos afectados previstos | .env raíz sólo lectura privada; documentación del servicio configurado; plan.md ADR/config; tests de configuración futuros |
| Dependencias | RAG-T00-02 |
| Pasos de implementación | Cargar LLM_API_URL, LLM_API_KEY, EMBEDDING_MODEL y LLM_MODEL con nombres exactos; validar presencia/valor no vacío/URL/modelos distintos. Modelo de embeddings para setup y retrieve, LLM_MODEL para generate_answer, endpoint y clave comunes. Verificar protocolo/rutas/capacidades/versiones/dimensión/límites del servicio existente mediante pruebas autorizadas; no registrar valores, elegir otros modelos ni ejecutar llamadas ahora. |
| Criterios de aceptación | Los cuatro nombres/configuración existentes se usan sin selectores paralelos; tests con mocks comprueban modelo correcto por función, endpoint/clave comunes, missing/empty/URL inválida/modelos iguales y ausencia de secretos en logs. Presencia y diferencia ya observadas en esta actualización documental; acceso efectivo/dimensión/límites siguen pendientes y tarea permanece Pendiente. |
| Pruebas necesarias | RAG-TEST-025, RAG-TEST-046, RAG-TEST-052; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T00-05 — Aprobaciones y gates

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Aprobar SDD y cambios futuros protegidos de forma concreta. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-041](spec.md#rag-req-041), [RAG-REQ-043](spec.md#rag-req-043), [RAG-REQ-048](spec.md#rag-req-048), [RAG-REQ-049](spec.md#rag-req-049), [RAG-REQ-055](spec.md#rag-req-055), [RAG-REQ-056](spec.md#rag-req-056), [RAG-REQ-060](spec.md#rag-req-060) |
| Archivos afectados previstos | spec.md, plan.md, tasks.md; ningún protegido se modifica |
| Dependencias | RAG-T00-03, RAG-T00-04 |
| Pasos de implementación | Revisar ADR y mapa coordinadores→Actor/capacidad/área; verificar la autorización educativa HC-RAG-COMPLIANCE-001 del responsable del proyecto sobre admisión/proveedores, sin atribuir revisión real a Claire; validar identidad/configuración del proveedor y documentar tratamiento/retención conocidos y pendientes; autorizar paquetes/lock/config/infra/storage/API/UI por alcance; separar operación destructiva de indexación ordinaria. |
| Criterios de aceptación | SDD aprobado con evidencia; alcance autorizado; proveedor/permisos no ambiguos; F01 bloqueada si falta gate crítico. |
| Pruebas necesarias | RAG-TEST-041, RAG-TEST-043, RAG-TEST-048, RAG-TEST-049, RAG-TEST-055, RAG-TEST-056, RAG-TEST-060; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F00: no marcar G00 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.

## Fase 01 — Knowledge Corpus

### RAG-T01-01 — Manifiesto de corpus

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Preparar identidad y procedencia sin reescribir originales. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-001](spec.md#rag-req-001), [RAG-REQ-014](spec.md#rag-req-014), [RAG-REQ-018](spec.md#rag-req-018), [RAG-REQ-057](spec.md#rag-req-057) |
| Archivos afectados previstos | docs/company-knowledge-base/*.md; data/process/rag-knowledge/manifest.json; data/pipelines/knowledge/src/healthcore_knowledge/corpus.py |
| Dependencias | RAG-T00-05 |
| Pasos de implementación | Incorporar/versionar copias sólo con autorización; allowlist rutas/UTF-8; hashes/pin/uso educativo; revisar PHI y detectar faltas/extras/symlinks. |
| Criterios de aceptación | Cuatro fuentes íntegras y originales intactos; manifiesto reproducible; no archivos ajenos ni PHI; fallo bloquea ingestión. |
| Pruebas necesarias | RAG-TEST-001, RAG-TEST-014, RAG-TEST-018, RAG-TEST-057; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T01-02 — Chunking semántico

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Preservar reglas y generar mínimo útil por documento. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-002](spec.md#rag-req-002), [RAG-REQ-016](spec.md#rag-req-016), [RAG-REQ-018](spec.md#rag-req-018), [RAG-REQ-032](spec.md#rag-req-032), [RAG-REQ-033](spec.md#rag-req-033), [RAG-REQ-034](spec.md#rag-req-034), [RAG-REQ-057](spec.md#rag-req-057) |
| Archivos afectados previstos | data/pipelines/knowledge/src/healthcore_knowledge/chunking.py; data/process/rag-knowledge/chunks.jsonl |
| Dependencias | RAG-T01-01 |
| Pasos de implementación | Parsear AST/lead-ins/listas/tablas; agrupar reglas+excepciones; asociar title/anchor/lineas; verificar cobertura; medir límites del modelo sin truncar reglas. |
| Criterios de aceptación | ≥3 chunks por documento, cobertura completa y excepciones indivisibles; conteo provisional14 sólo se sustituye con conteo medido. |
| Pruebas necesarias | RAG-TEST-002, RAG-TEST-016, RAG-TEST-018, RAG-TEST-032, RAG-TEST-033, RAG-TEST-034, RAG-TEST-057; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T01-03 — Pruebas de corpus y parser

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Demostrar integridad y límites del chunker sin red. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-001](spec.md#rag-req-001), [RAG-REQ-002](spec.md#rag-req-002), [RAG-REQ-014](spec.md#rag-req-014), [RAG-REQ-016](spec.md#rag-req-016), [RAG-REQ-018](spec.md#rag-req-018), [RAG-REQ-050](spec.md#rag-req-050), [RAG-REQ-057](spec.md#rag-req-057) |
| Archivos afectados previstos | data/pipelines/knowledge/tests/test_corpus.py, tests/test_chunking.py |
| Dependencias | RAG-T01-02 |
| Pasos de implementación | Fixtures sólo políticas y marcadores; encabezados, tablas/listas, exact24h, DocumentoA, contenido inválido/faltante y bloques largos; revisar cobertura por línea. |
| Criterios de aceptación | Parser no altera fuentes; cargo/excepción y cuatro pasos de referencia juntos; fixtures no tienen registros de pacientes; fallos no llegan a proveedores. |
| Pruebas necesarias | RAG-TEST-001, RAG-TEST-002, RAG-TEST-014, RAG-TEST-016, RAG-TEST-018, RAG-TEST-050, RAG-TEST-057; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F01: no marcar G01 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.

## Fase 02 — Embeddings & Qdrant

### RAG-T02-01 — Paquete y configuración

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Instalar una única implementación reutilizable con uv. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-025](spec.md#rag-req-025), [RAG-REQ-046](spec.md#rag-req-046), [RAG-REQ-049](spec.md#rag-req-049), [RAG-REQ-056](spec.md#rag-req-056) |
| Archivos afectados previstos | data/pipelines/knowledge/pyproject.toml, src/healthcore_knowledge/{config, runtime}.py; services/central-api/pyproject.toml, uv.lock, requirements.txt; Dockerfile/.dockerignore/Compose (protegidos) |
| Dependencias | RAG-T01-03 |
| Pasos de implementación | Autorizar dependencia local/SDKs; crear paquete src-layout; uv source path y export frozen; adaptar contexto Docker sólo tras aprobación; separar secretos Qdrant query/index; mapear las cuatro variables existentes de .env para los modelos sin aliases externos; validar configuración por etapa y carga explícita desde raíz/runtime. |
| Criterios de aceptación | Import healthcore_knowledge desde uv/API/image sin sys.path hacks; no workspace raíz ficticio; claves no incluidas en context/browser; versiones fijadas. |
| Pruebas necesarias | RAG-TEST-025, RAG-TEST-046, RAG-TEST-049, RAG-TEST-056; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T02-02 — embed() y perfil verificado

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Usar embeddings dedicados compartidos por index/query. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-004](spec.md#rag-req-004), [RAG-REQ-021](spec.md#rag-req-021), [RAG-REQ-024](spec.md#rag-req-024), [RAG-REQ-025](spec.md#rag-req-025) |
| Archivos afectados previstos | data/pipelines/knowledge/src/healthcore_knowledge/embeddings.py, tests/test_embeddings.py |
| Dependencias | RAG-T02-01 |
| Pasos de implementación | Implementar adaptador dedicado con EMBEDDING_MODEL mediante LLM_API_URL y LLM_API_KEY; usar ese embed para indexación/consulta, nunca LLM_MODEL; normalizar texto idéntico; descubrir dimensión mediante prueba educativa autorizada; validar floats finitos; registrar fingerprint sin secretos. |
| Criterios de aceptación | Contrato list[float] consistente; modelo generativo distinto; tests vacíos/NaN/dimensión incorrecta; dimensión/perfil medidos y documentados. |
| Pruebas necesarias | RAG-TEST-004, RAG-TEST-021, RAG-TEST-024, RAG-TEST-025; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T02-03 — Qdrant y compatibilidad

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Preparar almacenamiento propio y cliente de sólo lectura. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-017](spec.md#rag-req-017), [RAG-REQ-018](spec.md#rag-req-018), [RAG-REQ-021](spec.md#rag-req-021), [RAG-REQ-022](spec.md#rag-req-022), [RAG-REQ-055](spec.md#rag-req-055) |
| Archivos afectados previstos | data/pipelines/knowledge/src/healthcore_knowledge/vector_store.py, tests/test_vector_store.py; docker-compose.yaml/env (protegidos) |
| Dependencias | RAG-T02-02 |
| Pasos de implementación | Verificar versión/API del SDK/servidor; configurar instancia aislada autorizada; validar colección/perfil; crear sólo si inexistente y autorizado; UUID determinista; probar credenciales query/index mínimas. |
| Criterios de aceptación | healthcore_knowledge con dimensión/métrica verificada; incompatible no se recrea; cliente query no tiene permisos de mutación; contenido propio identificable. |
| Pruebas necesarias | RAG-TEST-017, RAG-TEST-018, RAG-TEST-021, RAG-TEST-022, RAG-TEST-055; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T02-04 — setup() idempotente y publicación

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Indexar corpus completo sin generaciones parcialmente visibles. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-001](spec.md#rag-req-001), [RAG-REQ-003](spec.md#rag-req-003), [RAG-REQ-016](spec.md#rag-req-016), [RAG-REQ-019](spec.md#rag-req-019), [RAG-REQ-020](spec.md#rag-req-020), [RAG-REQ-021](spec.md#rag-req-021), [RAG-REQ-022](spec.md#rag-req-022), [RAG-REQ-023](spec.md#rag-req-023), [RAG-REQ-048](spec.md#rag-req-048), [RAG-REQ-055](spec.md#rag-req-055) |
| Archivos afectados previstos | data/pipelines/knowledge/src/healthcore_knowledge/indexing.py, tests/test_indexing.py; data/process/rag-knowledge/index-state.json |
| Dependencias | RAG-T02-03, RAG-T01-03 |
| Pasos de implementación | Implementar staging generation/locks/manifiesto; upserts IDs estables; verificar conteos y perfil; publicar atómicamente; probar cambio/remoción/failpoints; cleanup sólo autorizado; CLI explícito. |
| Criterios de aceptación | Repetición estable; readers no mezclan revisiones; borrado requerido bloquea readiness; fallos no publican; ninguna creación/borrado/indexación en startup HTTP. |
| Pruebas necesarias | RAG-TEST-001, RAG-TEST-003, RAG-TEST-016, RAG-TEST-019, RAG-TEST-020, RAG-TEST-021, RAG-TEST-022, RAG-TEST-023, RAG-TEST-048, RAG-TEST-055; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F02: no marcar G02 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.

## Fase 03 — Retrieval

### RAG-T03-01 — retrieve() normalizado

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Recuperar contexto relevante con threshold explícito. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-004](spec.md#rag-req-004), [RAG-REQ-005](spec.md#rag-req-005), [RAG-REQ-018](spec.md#rag-req-018), [RAG-REQ-026](spec.md#rag-req-026), [RAG-REQ-027](spec.md#rag-req-027), [RAG-REQ-050](spec.md#rag-req-050) |
| Archivos afectados previstos | data/pipelines/knowledge/src/healthcore_knowledge/retrieval.py, tests/test_retrieval.py |
| Dependencias | RAG-T02-04 |
| Pasos de implementación | Embedding de pregunta; pin índice/perfil; consulta Qdrant k/score; validar payload/generación y ordenar; excluir bajo umbral; devolver dict sin objetos SDK; mocks de embeddings/Qdrant y red prohibida en suite offline. |
| Criterios de aceptación | Pruebas umbral igual/inferior/superior, 0/menos/más k, país/fuente corruptos; [] genuino; no relleno ni mezcla de generaciones. |
| Pruebas necesarias | RAG-TEST-004, RAG-TEST-005, RAG-TEST-018, RAG-TEST-026, RAG-TEST-027, RAG-TEST-050; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T03-02 — Parámetros candidatos y harness

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Preparar evaluación para elegir min_score sin ajustar al examen. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-013](spec.md#rag-req-013), [RAG-REQ-027](spec.md#rag-req-027), [RAG-REQ-051](spec.md#rag-req-051), [RAG-REQ-052](spec.md#rag-req-052) |
| Archivos afectados previstos | data/pipelines/knowledge/evaluation.py, tests/test_evaluation.py; data/eval/rag-knowledge-base/calibration-queries.json |
| Dependencias | RAG-T03-01 |
| Pasos de implementación | Definir score de métrica elegida y rango válido; preparar consultas de calibración separadas; medir ranking con presupuesto autorizado; no declarar umbral final hasta F07. |
| Criterios de aceptación | k=5 público y eval k=3; threshold candidato trazable a perfil; split/calibración sin contaminación del acceptance set. |
| Pruebas necesarias | RAG-TEST-013, RAG-TEST-027, RAG-TEST-051, RAG-TEST-052; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T03-03 — Fallos y estado del índice

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Diferenciar falta de conocimiento de servicio no preparado. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-012](spec.md#rag-req-012), [RAG-REQ-020](spec.md#rag-req-020), [RAG-REQ-021](spec.md#rag-req-021), [RAG-REQ-023](spec.md#rag-req-023), [RAG-REQ-046](spec.md#rag-req-046), [RAG-REQ-048](spec.md#rag-req-048), [RAG-REQ-055](spec.md#rag-req-055) |
| Archivos afectados previstos | data/pipelines/knowledge/src/healthcore_knowledge/errors.py, tests/test_retrieval_failures.py |
| Dependencias | RAG-T03-01 |
| Pasos de implementación | Probar índice ausente/dirty/perfil incompatible, timeout/candidato inválido; excepciones de dominio sanitizadas; comprobar bloqueo por revisión eliminada/cambiada. |
| Criterios de aceptación | [] sólo para búsqueda válida sin relevancia; errores tipados para fallos; ninguna respuesta obsoleta o texto sensible en logs/excepciones. |
| Pruebas necesarias | RAG-TEST-012, RAG-TEST-020, RAG-TEST-021, RAG-TEST-023, RAG-TEST-046, RAG-TEST-048, RAG-TEST-055; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F03: no marcar G03 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.

## Fase 04 — Generation

### RAG-T04-01 — Prompt y admisión de preguntas

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Delimitar contexto no confiable y propósito de políticas. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-008](spec.md#rag-req-008), [RAG-REQ-009](spec.md#rag-req-009), [RAG-REQ-010](spec.md#rag-req-010), [RAG-REQ-014](spec.md#rag-req-014), [RAG-REQ-028](spec.md#rag-req-028), [RAG-REQ-029](spec.md#rag-req-029), [RAG-REQ-031](spec.md#rag-req-031), [RAG-REQ-032](spec.md#rag-req-032), [RAG-REQ-033](spec.md#rag-req-033), [RAG-REQ-034](spec.md#rag-req-034), [RAG-REQ-043](spec.md#rag-req-043) |
| Archivos afectados previstos | data/pipelines/knowledge/src/healthcore_knowledge/prompting.py, admission.py; tests/test_safety.py |
| Dependencias | RAG-T03-03 |
| Pasos de implementación | Separar instrucciones/datos; bloquear propósito clínico/PHI antes de embed; contemplar US/UK/excepciones/billing/no-context; tratar contenido malicioso como datos; fixtures redactados. |
| Criterios de aceptación | No diagnósticos/historias ni instrucciones externas; no-show y fronteras exact24h correctas; privacidad revisada sin prometer detección infalible. |
| Pruebas necesarias | RAG-TEST-008, RAG-TEST-009, RAG-TEST-010, RAG-TEST-014, RAG-TEST-028, RAG-TEST-029, RAG-TEST-031, RAG-TEST-032, RAG-TEST-033, RAG-TEST-034, RAG-TEST-043; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T04-02 — generate_answer()

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Convertir contexto en respuesta profesional y trazable. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-006](spec.md#rag-req-006), [RAG-REQ-007](spec.md#rag-req-007), [RAG-REQ-008](spec.md#rag-req-008), [RAG-REQ-009](spec.md#rag-req-009), [RAG-REQ-010](spec.md#rag-req-010), [RAG-REQ-028](spec.md#rag-req-028), [RAG-REQ-029](spec.md#rag-req-029), [RAG-REQ-030](spec.md#rag-req-030), [RAG-REQ-032](spec.md#rag-req-032), [RAG-REQ-033](spec.md#rag-req-033), [RAG-REQ-034](spec.md#rag-req-034), [RAG-REQ-050](spec.md#rag-req-050), [RAG-REQ-053](spec.md#rag-req-053) |
| Archivos afectados previstos | data/pipelines/knowledge/src/healthcore_knowledge/generation.py, tests/test_generation.py |
| Dependencias | RAG-T04-01 |
| Pasos de implementación | Adaptador generativo separado usando LLM_MODEL con LLM_API_URL y LLM_API_KEY existentes; no usar EMBEDDING_MODEL para generar; prompt/citas de fuentes presentes; guardas de facts críticos y vacío; probar contradicciones/no-context/provider fail; mantener salida str; LLM simulado sin red en unitarias. |
| Criterios de aceptación | Generador invocado también con []; hechos/citas soportados y tono adecuado; unsupported/empty/unsafe no se publica como éxito; no SDK/vector/prompt al consumidor. |
| Pruebas necesarias | RAG-TEST-006, RAG-TEST-007, RAG-TEST-008, RAG-TEST-009, RAG-TEST-010, RAG-TEST-028, RAG-TEST-029, RAG-TEST-030, RAG-TEST-032, RAG-TEST-033, RAG-TEST-034, RAG-TEST-050, RAG-TEST-053; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T04-03 — query() y ciclo de vida

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Orquestar una sola recuperación y generación. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-012](spec.md#rag-req-012), [RAG-REQ-035](spec.md#rag-req-035), [RAG-REQ-044](spec.md#rag-req-044), [RAG-REQ-046](spec.md#rag-req-046), [RAG-REQ-047](spec.md#rag-req-047), [RAG-REQ-048](spec.md#rag-req-048) |
| Archivos afectados previstos | data/pipelines/knowledge/src/healthcore_knowledge/pipeline.py, tests/test_rag.py; runtime.py |
| Dependencias | RAG-T04-02 |
| Pasos de implementación | Componer retrieve+generate una vez; runtime/adapters inyectables; presupuestos/limpieza/cancelación; medir etapas sólo metadata; exponer funciones independientes. |
| Criterios de aceptación | Spies prueban1+1 y retorno modelo; imports sin FastAPI; errores controlados; no queries persistidas ni memoria conversacional. |
| Pruebas necesarias | RAG-TEST-012, RAG-TEST-035, RAG-TEST-044, RAG-TEST-046, RAG-TEST-047, RAG-TEST-048; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F04: no marcar G04 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.

## Fase 05 — FastAPI

### RAG-T05-01 — Política de acceso

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Integrar identidad/coordinadores con mínimo privilegio. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-041](spec.md#rag-req-041), [RAG-REQ-043](spec.md#rag-req-043), [RAG-REQ-059](spec.md#rag-req-059), [RAG-REQ-060](spec.md#rag-req-060) |
| Archivos afectados previstos | services/central-api/app/auth/roles.py y policies.py; app/knowledge/policies.py; tests/test_knowledge_authorization.py (protegidos) |
| Dependencias | RAG-T04-03, RAG-T00-05 |
| Pasos de implementación | Aplicar mapa aprobado a Actor/get_current_actor/require_capability; validar responsibleArea/área si se eligió; comprobar compatibilidad connect probe; no permitir por claims de UI. |
| Criterios de aceptación | 401/403 antes de proveedores; coordinador educativo aprobado accede; roles ajenos denegados; no hereda privilegios de inventario/admin ni se añade SSO. |
| Pruebas necesarias | RAG-TEST-041, RAG-TEST-043, RAG-TEST-059, RAG-TEST-060; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T05-02 — Endpoint y schemas

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Añadir POST /knowledge/query con contrato mínimo. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-011](spec.md#rag-req-011), [RAG-REQ-012](spec.md#rag-req-012), [RAG-REQ-035](spec.md#rag-req-035), [RAG-REQ-042](spec.md#rag-req-042), [RAG-REQ-045](spec.md#rag-req-045), [RAG-REQ-047](spec.md#rag-req-047), [RAG-REQ-048](spec.md#rag-req-048), [RAG-REQ-059](spec.md#rag-req-059) |
| Archivos afectados previstos | services/central-api/app/knowledge/{router, schemas}.py; app/main.py; tests/test_knowledge_api.py, test_auth.py (contratos protegidos) |
| Dependencias | RAG-T05-01 |
| Pasos de implementación | Schemas strict question/answer; body limit y errores redacted específicos; ejecutar query fuera del event loop; headers privados; no auto setup; añadir router/OpenAPI. |
| Criterios de aceptación | 200 answer; 401/403/413/422/503 seguros; 42paths/49ops sólo si baseline sin otros cambios; query reuse y rutas antiguas intactas. |
| Pruebas necesarias | RAG-TEST-011, RAG-TEST-012, RAG-TEST-035, RAG-TEST-042, RAG-TEST-045, RAG-TEST-047, RAG-TEST-048, RAG-TEST-059; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T05-03 — Regresión HTTP y deadlines

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Validar compatibilidad real sin datos existentes. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-012](spec.md#rag-req-012), [RAG-REQ-041](spec.md#rag-req-041), [RAG-REQ-042](spec.md#rag-req-042), [RAG-REQ-044](spec.md#rag-req-044), [RAG-REQ-045](spec.md#rag-req-045), [RAG-REQ-046](spec.md#rag-req-046), [RAG-REQ-047](spec.md#rag-req-047), [RAG-REQ-048](spec.md#rag-req-048), [RAG-REQ-050](spec.md#rag-req-050), [RAG-REQ-059](spec.md#rag-req-059) |
| Archivos afectados previstos | services/central-api/tests/test_knowledge_api.py, test_knowledge_concurrency.py, tests existentes |
| Dependencias | RAG-T05-02 |
| Pasos de implementación | Mocks offline y Qdrant/model sandbox sólo opt-in; /health paralelo; logs privados; desconexión; comparar OpenAPI y permisos; medir tiempo total vs proxies. |
| Criterios de aceptación | Pruebas HTTP/concurrencia/regresión obligatorias pasan; no health dependiente de modelos; presupuesto aprobado antes de avanzar a UI. |
| Pruebas necesarias | RAG-TEST-012, RAG-TEST-041, RAG-TEST-042, RAG-TEST-044, RAG-TEST-045, RAG-TEST-046, RAG-TEST-047, RAG-TEST-048, RAG-TEST-050, RAG-TEST-059; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F05: no marcar G05 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.

## Fase 06 — Backoffice UI

### RAG-T06-01 — Vista Knowledge en Next.js

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Añadir formulario mínimo reutilizando diseño y sesión. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-036](spec.md#rag-req-036), [RAG-REQ-037](spec.md#rag-req-037), [RAG-REQ-038](spec.md#rag-req-038), [RAG-REQ-058](spec.md#rag-req-058) |
| Archivos afectados previstos | uis/backoffice/src/app/knowledge/page.tsx, src/features/knowledge/query-view.tsx, src/components/app-shell.tsx |
| Dependencias | RAG-T05-03 |
| Pasos de implementación | PageHeader/textarea/Button/errors; guard submit ref; loading/answer/error; clear al disconnect/reload; aviso no datos personales; sin chat ni histórico. |
| Criterios de aceptación | Página /next/knowledge con etiquetado/foco; 0 duplicados accidentales; no respuesta vacía por fallo; todo en backoffice existente. |
| Pruebas necesarias | RAG-TEST-036, RAG-TEST-037, RAG-TEST-038, RAG-TEST-058; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T06-02 — Proxy y cliente POST de consulta

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Añadir allowlist y semántica read-only sin debilitar writes. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-011](spec.md#rag-req-011), [RAG-REQ-037](spec.md#rag-req-037), [RAG-REQ-038](spec.md#rag-req-038), [RAG-REQ-039](spec.md#rag-req-039), [RAG-REQ-041](spec.md#rag-req-041), [RAG-REQ-045](spec.md#rag-req-045), [RAG-REQ-046](spec.md#rag-req-046), [RAG-REQ-059](spec.md#rag-req-059) |
| Archivos afectados previstos | uis/backoffice/src/lib/api/{client, forward, generated, types}.ts; contracts/openapi.json; tests/forward.test.ts, client.test.ts (conexiones protegidas) |
| Dependencias | RAG-T06-01 |
| Pasos de implementación | Actualizar snapshot/tipos; allowlist sólo POST knowledge/query; semántica POST-read para errors/cancel/manual retry; no marcar mutaciones existentes como lectura; validar budgets y secretos sólo servidor. |
| Criterios de aceptación | Bearer y private/no-store; contratos/types: check; no auth/tokens proxy; preguntas no en URL/logs; otras operaciones mantienen uncertain-write safeguards. |
| Pruebas necesarias | RAG-TEST-011, RAG-TEST-037, RAG-TEST-038, RAG-TEST-039, RAG-TEST-041, RAG-TEST-045, RAG-TEST-046, RAG-TEST-059; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T06-03 — Pruebas UI y accesibilidad

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Demostrar estados y seguridad visual/sesión. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-036](spec.md#rag-req-036), [RAG-REQ-037](spec.md#rag-req-037), [RAG-REQ-038](spec.md#rag-req-038), [RAG-REQ-039](spec.md#rag-req-039), [RAG-REQ-058](spec.md#rag-req-058), [RAG-REQ-059](spec.md#rag-req-059) |
| Archivos afectados previstos | uis/backoffice/tests/knowledge.test.tsx, tests/e2e/knowledge.spec.ts |
| Dependencias | RAG-T06-02 |
| Pasos de implementación | Tests dobleclick/Enter, loading/fallos, 401logout, respuesta tardía, HTML adversarial; teclado/Axe/reflow; sólo tema claro vigente, temas extra si existen. |
| Criterios de aceptación | Flujo accesible y texto inerte; ningún storage de pregunta/answer/JWT; UI comunica error sin consejo de historial de mutación; E2E aislado. |
| Pruebas necesarias | RAG-TEST-036, RAG-TEST-037, RAG-TEST-038, RAG-TEST-039, RAG-TEST-058, RAG-TEST-059; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F06: no marcar G06 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.

## Fase 07 — Evaluation

### RAG-T07-01 — Dataset y relevancia congelados

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Crear al menos8 casos verificables sobre cuatro documentos. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-013](spec.md#rag-req-013), [RAG-REQ-018](spec.md#rag-req-018), [RAG-REQ-051](spec.md#rag-req-051), [RAG-REQ-052](spec.md#rag-req-052) |
| Archivos afectados previstos | data/eval/test-queries.json; data/eval/rag-knowledge-base/calibration-queries.json; data/pipelines/knowledge/tests/test_evaluation.py |
| Dependencias | RAG-T06-03, RAG-T03-02 |
| Pasos de implementación | Revisar referencias semánticas/hashes con fuentes;≥2 preguntas por documento; separar negativos/calibración; resolver anchors→chunks; congelar acceptance antes de score final. |
| Criterios de aceptación | N≥8 sobre los 4 documentos; cada caso tiene referencia verificable; ningún modelo decide automáticamente gold; sin pacientes ni IDs de historial. |
| Pruebas necesarias | RAG-TEST-013, RAG-TEST-018, RAG-TEST-051, RAG-TEST-052; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T07-02 — Recall@3 y elección final

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Medir criterio del curso con threshold ya congelado. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-005](spec.md#rag-req-005), [RAG-REQ-013](spec.md#rag-req-013), [RAG-REQ-024](spec.md#rag-req-024), [RAG-REQ-025](spec.md#rag-req-025), [RAG-REQ-027](spec.md#rag-req-027), [RAG-REQ-051](spec.md#rag-req-051), [RAG-REQ-052](spec.md#rag-req-052) |
| Archivos afectados previstos | data/eval/rag-knowledge-base/retrieval-report.json; data/pipelines/knowledge/evaluation.py |
| Dependencias | RAG-T07-01 |
| Pasos de implementación | Calibrar sólo dev; congelar modelo/dimensión/métrica/min_score; evaluar top3 filtrado; registrar ranking/hits sin preguntas sensibles; medir variante trueRecall separada si procede. |
| Criterios de aceptación | Course Recall@3≥0.80; fórmula/N/seeds/revisiones/config documentados; si falla, nueva versión y nuevo holdout o aprobación de protocolo, no editar respuestas esperadas para pasar. |
| Pruebas necesarias | RAG-TEST-005, RAG-TEST-013, RAG-TEST-024, RAG-TEST-025, RAG-TEST-027, RAG-TEST-051, RAG-TEST-052; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T07-03 — Faithfulness y seguridad de negocio

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Verificar hechos críticos y abstención además de retrieval. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-006](spec.md#rag-req-006), [RAG-REQ-007](spec.md#rag-req-007), [RAG-REQ-008](spec.md#rag-req-008), [RAG-REQ-009](spec.md#rag-req-009), [RAG-REQ-010](spec.md#rag-req-010), [RAG-REQ-014](spec.md#rag-req-014), [RAG-REQ-028](spec.md#rag-req-028), [RAG-REQ-029](spec.md#rag-req-029), [RAG-REQ-030](spec.md#rag-req-030), [RAG-REQ-031](spec.md#rag-req-031), [RAG-REQ-032](spec.md#rag-req-032), [RAG-REQ-033](spec.md#rag-req-033), [RAG-REQ-034](spec.md#rag-req-034), [RAG-REQ-043](spec.md#rag-req-043), [RAG-REQ-053](spec.md#rag-req-053) |
| Archivos afectados previstos | data/eval/rag-knowledge-base/answer-quality-cases.json, answer-quality-report.json; data/pipelines/knowledge/tests/test_safety.py |
| Dependencias | RAG-T07-02 |
| Pasos de implementación | Batería de hechos por país/payer/plazos, exact24h, desconocidos, no-context, injection; controles y revisión humana; no métricas lexicales como sustituto de evidencia. |
| Criterios de aceptación | Sin hechos críticos contradictorios en batería; citas válidas; adversarial no secretos; no PHI en corpus/prompts/fixtures; límites empíricos explicados. |
| Pruebas necesarias | RAG-TEST-006, RAG-TEST-007, RAG-TEST-008, RAG-TEST-009, RAG-TEST-010, RAG-TEST-014, RAG-TEST-028, RAG-TEST-029, RAG-TEST-030, RAG-TEST-031, RAG-TEST-032, RAG-TEST-033, RAG-TEST-034, RAG-TEST-043, RAG-TEST-053; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T07-04 — Fiabilidad y rendimiento medidos

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Comprobar fallos/reindexación/concurrencia y budgets reales. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-003](spec.md#rag-req-003), [RAG-REQ-012](spec.md#rag-req-012), [RAG-REQ-019](spec.md#rag-req-019), [RAG-REQ-020](spec.md#rag-req-020), [RAG-REQ-021](spec.md#rag-req-021), [RAG-REQ-023](spec.md#rag-req-023), [RAG-REQ-044](spec.md#rag-req-044), [RAG-REQ-045](spec.md#rag-req-045), [RAG-REQ-046](spec.md#rag-req-046), [RAG-REQ-047](spec.md#rag-req-047), [RAG-REQ-048](spec.md#rag-req-048), [RAG-REQ-054](spec.md#rag-req-054), [RAG-REQ-055](spec.md#rag-req-055) |
| Archivos afectados previstos | data/eval/rag-knowledge-base/runtime-report.json; data/pipelines/knowledge/tests/test_indexing.py; services/central-api/tests/test_knowledge_concurrency.py |
| Dependencias | RAG-T07-03 |
| Pasos de implementación | Failpoints de proveedores/publicación y reader locks; registrar latencias por etapa, N/carga/config; asegurar no logs de contenido; revisar10s/15s existentes con medición. |
| Criterios de aceptación | Fallos controlados y sin fuentes stale; sin bloqueo de /health; deadlines coherentes aprobados; ningún SLA o coste inventado. |
| Pruebas necesarias | RAG-TEST-003, RAG-TEST-012, RAG-TEST-019, RAG-TEST-020, RAG-TEST-021, RAG-TEST-023, RAG-TEST-044, RAG-TEST-045, RAG-TEST-046, RAG-TEST-047, RAG-TEST-048, RAG-TEST-054, RAG-TEST-055; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F07: no marcar G07 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.

## Fase 08 — Documentation

### RAG-T08-01 — Diseño RAG final

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Explicar parámetros reales y decisiones resueltas. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-018](spec.md#rag-req-018), [RAG-REQ-025](spec.md#rag-req-025), [RAG-REQ-027](spec.md#rag-req-027), [RAG-REQ-040](spec.md#rag-req-040), [RAG-REQ-051](spec.md#rag-req-051), [RAG-REQ-052](spec.md#rag-req-052), [RAG-REQ-054](spec.md#rag-req-054), [RAG-REQ-057](spec.md#rag-req-057) |
| Archivos afectados previstos | docs/rag/rag-design.md; data/pipelines/knowledge/README.md, README.es.md; services/central-api/README.md/es |
| Dependencias | RAG-T07-04 |
| Pasos de implementación | Documentar flujo/endpoints/corpus/chunks/IDs/generaciones/modelos/dimensión/métrica/threshold/Recall/faithfulness; enlazar evidencia y decisiones. |
| Criterios de aceptación | Documento reproducible con conteos/modelos medidos; no capacidades clínicas ficticias; fuente académica/discrepancias claras; README bilingües. |
| Pruebas necesarias | RAG-TEST-018, RAG-TEST-025, RAG-TEST-027, RAG-TEST-040, RAG-TEST-051, RAG-TEST-052, RAG-TEST-054, RAG-TEST-057; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T08-02 — Guía operativa y configuración

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Objetivo | Documentar indexación explícita, límites y recuperación. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-020](spec.md#rag-req-020), [RAG-REQ-021](spec.md#rag-req-021), [RAG-REQ-023](spec.md#rag-req-023), [RAG-REQ-040](spec.md#rag-req-040), [RAG-REQ-044](spec.md#rag-req-044), [RAG-REQ-046](spec.md#rag-req-046), [RAG-REQ-048](spec.md#rag-req-048), [RAG-REQ-049](spec.md#rag-req-049), [RAG-REQ-055](spec.md#rag-req-055), [RAG-REQ-056](spec.md#rag-req-056), [RAG-REQ-060](spec.md#rag-req-060) |
| Archivos afectados previstos | docs/rag/rag-design.md; README API/pipeline/UI; .env.example y Compose sólo si autorizados |
| Dependencias | RAG-T08-01 |
| Pasos de implementación | Comandos uv/CLI/test offline/opt-in; secretos fuera Git; readiness, document remove/change, rollback y GC autorizado; preservar volúmenes actuales. |
| Criterios de aceptación | Otro desarrollador reproduce corpus/eval sin secretos reales; cambios incompatibles no recrean colecciones automáticamente; publicación/cleanup precisos. |
| Pruebas necesarias | RAG-TEST-020, RAG-TEST-021, RAG-TEST-023, RAG-TEST-040, RAG-TEST-044, RAG-TEST-046, RAG-TEST-048, RAG-TEST-049, RAG-TEST-055, RAG-TEST-056, RAG-TEST-060; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F08: no marcar G08 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.

## Fase 09 — Validation & Delivery

### RAG-T09-01 — Validación integral y review

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Estado actual — 2026-11-29 | PASS; revisión final y evidencia en final-delivery-review.md |
| Objetivo | Resolver cada criterio con evidencia antes de entrega. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-001](spec.md#rag-req-001), [RAG-REQ-002](spec.md#rag-req-002), [RAG-REQ-003](spec.md#rag-req-003), [RAG-REQ-004](spec.md#rag-req-004), [RAG-REQ-005](spec.md#rag-req-005), [RAG-REQ-006](spec.md#rag-req-006), [RAG-REQ-007](spec.md#rag-req-007), [RAG-REQ-008](spec.md#rag-req-008), [RAG-REQ-009](spec.md#rag-req-009), [RAG-REQ-010](spec.md#rag-req-010), [RAG-REQ-011](spec.md#rag-req-011), [RAG-REQ-012](spec.md#rag-req-012), [RAG-REQ-013](spec.md#rag-req-013), [RAG-REQ-014](spec.md#rag-req-014), [RAG-REQ-015](spec.md#rag-req-015), [RAG-REQ-016](spec.md#rag-req-016), [RAG-REQ-017](spec.md#rag-req-017), [RAG-REQ-018](spec.md#rag-req-018), [RAG-REQ-019](spec.md#rag-req-019), [RAG-REQ-020](spec.md#rag-req-020), [RAG-REQ-021](spec.md#rag-req-021), [RAG-REQ-022](spec.md#rag-req-022), [RAG-REQ-023](spec.md#rag-req-023), [RAG-REQ-024](spec.md#rag-req-024), [RAG-REQ-025](spec.md#rag-req-025), [RAG-REQ-026](spec.md#rag-req-026), [RAG-REQ-027](spec.md#rag-req-027), [RAG-REQ-028](spec.md#rag-req-028), [RAG-REQ-029](spec.md#rag-req-029), [RAG-REQ-030](spec.md#rag-req-030), [RAG-REQ-031](spec.md#rag-req-031), [RAG-REQ-032](spec.md#rag-req-032), [RAG-REQ-033](spec.md#rag-req-033), [RAG-REQ-034](spec.md#rag-req-034), [RAG-REQ-035](spec.md#rag-req-035), [RAG-REQ-036](spec.md#rag-req-036), [RAG-REQ-037](spec.md#rag-req-037), [RAG-REQ-038](spec.md#rag-req-038), [RAG-REQ-039](spec.md#rag-req-039), [RAG-REQ-040](spec.md#rag-req-040), [RAG-REQ-041](spec.md#rag-req-041), [RAG-REQ-042](spec.md#rag-req-042), [RAG-REQ-043](spec.md#rag-req-043), [RAG-REQ-044](spec.md#rag-req-044), [RAG-REQ-045](spec.md#rag-req-045), [RAG-REQ-046](spec.md#rag-req-046), [RAG-REQ-047](spec.md#rag-req-047), [RAG-REQ-048](spec.md#rag-req-048), [RAG-REQ-049](spec.md#rag-req-049), [RAG-REQ-050](spec.md#rag-req-050), [RAG-REQ-051](spec.md#rag-req-051), [RAG-REQ-052](spec.md#rag-req-052), [RAG-REQ-053](spec.md#rag-req-053), [RAG-REQ-054](spec.md#rag-req-054), [RAG-REQ-055](spec.md#rag-req-055), [RAG-REQ-056](spec.md#rag-req-056), [RAG-REQ-057](spec.md#rag-req-057), [RAG-REQ-058](spec.md#rag-req-058), [RAG-REQ-059](spec.md#rag-req-059), [RAG-REQ-060](spec.md#rag-req-060) |
| Archivos afectados previstos | Tres SDD, docs/rag/rag-design.md, tests/artifacts y diff completo |
| Dependencias | RAG-T08-02 |
| Pasos de implementación | Revalidar contexto; suites aisladas unit/integration/API/UI/eval; reviewer check todosREQ; security/Claire y criterios de 4Geeks; ejecutar validate-delivery en sólo lectura. |
| Criterios de aceptación | Sin FAIL/gate crítico/BLOCKED; requisitos y golden refs verificables; no datos/secretos; aceptación del scope demostrada, sin producción. |
| Pruebas necesarias | RAG-TEST-001, RAG-TEST-002, RAG-TEST-003, RAG-TEST-004, RAG-TEST-005, RAG-TEST-006, RAG-TEST-007, RAG-TEST-008, RAG-TEST-009, RAG-TEST-010, RAG-TEST-011, RAG-TEST-012, RAG-TEST-013, RAG-TEST-014, RAG-TEST-015, RAG-TEST-016, RAG-TEST-017, RAG-TEST-018, RAG-TEST-019, RAG-TEST-020, RAG-TEST-021, RAG-TEST-022, RAG-TEST-023, RAG-TEST-024, RAG-TEST-025, RAG-TEST-026, RAG-TEST-027, RAG-TEST-028, RAG-TEST-029, RAG-TEST-030, RAG-TEST-031, RAG-TEST-032, RAG-TEST-033, RAG-TEST-034, RAG-TEST-035, RAG-TEST-036, RAG-TEST-037, RAG-TEST-038, RAG-TEST-039, RAG-TEST-040, RAG-TEST-041, RAG-TEST-042, RAG-TEST-043, RAG-TEST-044, RAG-TEST-045, RAG-TEST-046, RAG-TEST-047, RAG-TEST-048, RAG-TEST-049, RAG-TEST-050, RAG-TEST-051, RAG-TEST-052, RAG-TEST-053, RAG-TEST-054, RAG-TEST-055, RAG-TEST-056, RAG-TEST-057, RAG-TEST-058, RAG-TEST-059, RAG-TEST-060; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T09-02 — Commits y PR autorizados

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Estado actual — 2026-11-29 | Completada mediante ocho commits y merge directo autorizado ca3ecab; PR no creado |
| Objetivo | Preparar entrega incremental revisable. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-015](spec.md#rag-req-015), [RAG-REQ-040](spec.md#rag-req-040), [RAG-REQ-049](spec.md#rag-req-049), [RAG-REQ-059](spec.md#rag-req-059), [RAG-REQ-060](spec.md#rag-req-060) |
| Archivos afectados previstos | Git y PR; archivos sólo del alcance aprobado |
| Dependencias | RAG-T09-01 |
| Pasos de implementación | Solicitar permiso concreto para commit/push/PR; separar corpus, paquete/pipeline, API/UI/eval coherentemente; PR futuro feat: rag knowledge base con ejemplo real educativo, counter y diseño. |
| Criterios de aceptación | Cada commit válido y autorizado; no squash sin petición; sin documentos no aprobados; ejemplo es salida realmente obtenida, no fabricada. |
| Pruebas necesarias | RAG-TEST-015, RAG-TEST-040, RAG-TEST-049, RAG-TEST-059, RAG-TEST-060; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

### RAG-T09-03 — Sign-off tech lead

PRECONDITION: CONTEXT.md reviewed and validated.

| Atributo | Especificación de la tarea |
|---|---|
| Estado inicial | Pendiente |
| Estado actual — 2026-11-29 | PASS; aceptación humana final registrada en human-final-acceptance.md |
| Objetivo | Cerrar el hito sólo con aceptación humana registrada. |
| Descripción | Trabajo incremental de esta fase, limitado a los archivos enumerados y autorizaciones del gate; no implementar fases posteriores ni modificar originales/protegidos por inferencia. |
| Requisitos EARS | [RAG-REQ-013](spec.md#rag-req-013), [RAG-REQ-014](spec.md#rag-req-014), [RAG-REQ-040](spec.md#rag-req-040), [RAG-REQ-053](spec.md#rag-req-053), [RAG-REQ-060](spec.md#rag-req-060) |
| Archivos afectados previstos | PR/evidencia y docs/rag/rag-design.md |
| Dependencias | RAG-T09-02 |
| Pasos de implementación | Presentar4Geeks acceptance y límites; obtener sign-off tech lead; confirmar revisión de privacidad/proveedores; operaciones de merge/despliegue requieren permisos distintos. |
| Criterios de aceptación | Aprobación verificable del hito; no equivalente a HIPAA/UK GDPR ni piloto/producción; sin cierre automático por skill/tests. |
| Pruebas necesarias | RAG-TEST-013, RAG-TEST-014, RAG-TEST-040, RAG-TEST-053, RAG-TEST-060; ver casos y nivel en spec/plan; mocks sin red por defecto y recursos reales sólo aislados/opt-in autorizados |
| Evidencia de finalización exigida | SHA/HEAD y contexto revisado; diff de alcance; comandos/resultados exit code; fixtures/referencias verificables; resultados de pruebas/counters/mediciones y aprobación correspondiente. No disponible todavía para esta tarea futura. |

Punto de control F09: no marcar G09 PASS hasta reunir todas las evidencias de estas tareas y criterios del plan. Un FAIL/BLOCKED mantiene la fase y las dependientes sin completar.


## Primera acción y límites de entrega

Tras aprobación del SDD ejecutar RAG-T00-01; releer y fijar CONTEXT/baseline. No instalar dependencias ni crearQdrant para resolver discovery por inferencia. Las fuentes ya fueron encontradas/comparadas; validar su revisión actual. La selección de modelos/credencial ya está fijada por .env y la instrucción S5. RAG-T00-04 verifica carga/compatibilidad/límites y RAG-T00-05 mantiene las aprobaciones de acceso/admisión; no se buscan IDs ni claves nuevos.

F01 no implica editar fuentes ni comprometerlas sin autorización. F02 no autoriza borrarcolecciones ni recrear una dimensión incompatible. F09 no permite commit/push/PR/merge/desplegar sólo por aparecer en tareas. Esperar sign-offtechlead para cierre del hito; no equivale a autorización clínica/producción.

## Revisión de coherencia documental de esta elaboración

Criterios a comprobar antes de entregar los tres archivos:

1. 60 REQ estables, EARS con fuente, justificación, Must, aceptación, test y dependencias; ninguno aprobado sin evidencia.
2. CadaREQ figura en spec→fuente→test→tareas y en cobertura del plan; 33 tareas, dependencias secuenciales y PRECONDITION por tarea.
3. Fuentes originales/copias4/4 presentes con hashes idénticos; briefing=CONTEXT; Hito7 leídos. Mínimos≥3 chunks/≥8 queries/Recallcourse≥0.80 y colección exacta definidos.
4. Cinco funciones sync separadas, API mínimareutilizaquery; UI existente y riesgos dePOST-read/probe/timeouts/packaging reflejados.
5. Conteos/modelos/dimensión/min_score/latenciapendientes no presentados como medidos. No despliegue, modeloentitlement niKPIruntime acreditados.
6. Corpusoriginal y todosarchivosprevios unchanged; solamente spec/plan/tasks nuevos; sin staging/commits.

La comprobación final de esta entrega se registra a continuación. El resultado documental PASS no aprueba el SDD ni completa tareas futuras; el runtime RAG no se declara implementado ni listo.


## Revisión final de entrega documental — validate-delivery

**Tarea:** generar únicamente spec.md, plan.md y tasks.md del Hito7, con discovery, EARS, arquitectura, gates y trazabilidad.

**Referencia:** feature/rag-knowledge-base, HEAD09cc3ac3ef827b11c3e7d2255bae4a17a43c1af8; fecha2026-11-28. Ningún commit ni staging realizado en esta entrega.

**Archivos inspeccionados:** tres SDD completos; CONTEXT/AGENTS/Memory obligatorio/índices/conventions; Rules siempre activas y por ámbito; README y código/config de API/backoffice/data; enunciado/contexto del Hito7/briefing originales del syllabus y los cuatro documentos originales y copias; historial SDD pertinente y contratos OpenAPI. Se leyó explícitamente la skill validate-delivery; no se asume activación automática.

| Criterio | Estado documental | Método y evidencia observada |
|---|---|---|
| AC-01 Contexto | PASS | Lectura completa obligatoria y SHA256 del contexto verificado antes de cada operación de elaboración/revisión. Fuentes/code/Rules leídos según discovery de spec. |
| AC-02 Negocio | PASS | D1–D4 idénticos a originales del curso; excepciones/plazos/regiones derivadas de esas fuentes. Automatizaciones descritas como escenario educativo, sin capacidad clínica implementada afirmada. |
| AC-03 Arquitectura | PASS | Una API central y backoffice real; pipeline único propuesto en data/pipelines con instalación uv/build explícita, sin app nueva ni código en data/process. |
| AC-04 Rules | PASS | Archivos existentes/protegidos intactos; sólo tres Markdown autorizados. Futuros uv/pnpm, README bilingües, datos separados y permisos definidos en tareas, sin ejecución implícita. |
| AC-05 Protegidos | PASS | No cambios a CONTEXT, Memory, Rules, secretos, auth, API real, infraestructura o migraciones. Propuestas futuras identifican aprobación necesaria, no la conceden. |
| AC-06 Secretos/PHI | PASS | Texto nuevo revisado y escaneo limitado sin patrones de claves privadas/tokens; corpus exclusivamente políticas educativas; fixtures futuras sólo políticas/marcadores, sin pacientes. |
| AC-07 Validaciones | PASS | Validador documental exit0:60 REQ completos,33 tareas,10 fases,20 secciones spec,5 firmas parseables,8 casos evaluativos con referencias,4 fuentes iguales, links/anchors/fences/whitespace y límites de archivos. No test RAG/runtime ejecutado porque no hay implementación. |
| AC-08 Criterios SDD | PASS | Requisito→fuente→prueba→tarea completo en spec y cobertura en plan; todas las tareas tienen atributos/PRECONDITION, dependencias previas sin ciclos y estado Pendiente; colección exacta/mínimos/KPI/reglas de negocio presentes. |
| AC-09 Scope | PASS | Baseline de618 archivos previos byte-identical; exactamente3 archivos nuevos del alcance; corpus4 existente sigue no rastreado e intacto; HEAD/branch/index no cambian. |
| AC-10 Evidencia | PASS | Fuentes/pins/SHA en spec; matrices explícitas; comandos y comprobaciones de la sesión; validador temporal y baseline en /private/tmp. No resultados de modelos o Recall fabricados. |

**Comandos de validación documental ejecutados:**

~~~sh
python3 /private/tmp/validate_healthcore_rag_sdd.py
git diff --check
git status --porcelain=v1 -uall
~~~

Validador: **PASS, exit0**. Comprueba60 requisitos EARS (38 funcionales/22 no funcionales),33 tareas completas y sus pruebas/dependencias,10 fases/20 secciones,cinco firmas válidas de Python,8 preguntas planificadas sobre fuentes verificadas,links/anchors/Markdown/escaneo limitado y618 archivos preexistentes intactos. git diff --check: **PASS, exit0**; los archivos no rastreados se revisan además con el validador (git diff sólo no los cubre). Estado esperado: cuatro fuentes no rastreadas preexistentes y los tres SDD nuevos, sin staged/unstaged de archivos existentes.

**NOT RUN:** setup, embed, retrieve, generate_answer, query, creación Qdrant, instalación de dependencias, builds/tests de aplicación, medición Recall/faithfulness reales, cambios de Compose/CI/env/migraciones. No son acciones autorizadas de esta entrega documental. No se presenta la validación739/67/19 del hito anterior como test de RAG.

**Riesgos y pendientes:** B01 aprobación del SDD/protegidos; B02 compatibilidad técnica del servicio/modelos ya definidos en .env (selección/configuración resuelta); B03 permisos de coordinador, admisión y revisión Claire/proveedores; B04 versiones/packaging/infra/storage; B05 medición dimensión/métrica/umbral/budgets en su fase. Exactamente24h y DocumentoA se mantienen como incertidumbre documental. Artefactos de validación temporales pueden caducar; las matrices/fuentes/hashes quedan en estos SDD. Ningún pendiente se declara aprobado o implementado.

**Recomendaciones:** revisar y aprobar el SDD y sus decisiones propuestas; comenzar RAG-T00-01 y resolver compatibilidad del servicio y permisos antes de fases dependientes. No empezar a indexar o instalar por el resultado de esta revisión.

**Estado final: PASS**, exclusivamente para los tres documentos solicitados y su coherencia/trazabilidad/alcance. El SDD continúa pendiente de aprobación y todas las tareas futuras Pendiente; el sistema RAG no está construido ni aprobado para piloto/producción.


## Validación de la actualización S5 — configuración existente

Alcance autorizado por el usuario: modificar únicamente spec.md, plan.md y tasks.md para usar LLM_API_URL, LLM_API_KEY, EMBEDDING_MODEL y LLM_MODEL ya definidos en .env. Se comprobó la lectura con el parser dotenv existente del entorno de la API, sin instalar nada, divulgar valores, ejecutar llamadas al servicio o cambiar .env.

Resultado observado: las cuatro variables están presentes/no vacías; EMBEDDING_MODEL y LLM_MODEL son distintos; la URL del servicio es HTTP(S) absoluta sin credenciales/query/fragment. Los documentos usan un endpoint y una clave comunes al servicio, con dos adaptadores/modelos dedicados. Se retiraron los selectores y claves de modelos paralelos propuestos anteriormente. Sólo ADR-RAG-03 respecto a selección/configuración está aprobado por la instrucción S5; compatibilidad y aprobación del SDD/implementación siguen pendientes.

Comprobaciones ejecutadas después de actualizar los tres archivos:

~~~sh
python3 /private/tmp/validate_healthcore_rag_sdd.py
services/central-api/.venv/bin/python /private/tmp/validate_healthcore_rag_model_config.py
git diff --check
~~~

**PASS, exit0:** se mantienen60 requisitos/33 tareas y trazabilidad sin ciclos; nombres de configuración exactos en los tres SDD; sin selectores alternativos; .env byte-identical; ninguna clave copiada a documentación. Sólo cambian los tres SDD del alcance. Las tareas de compatibilidad, medidas de dimensión/umbral/límites y permisos permanecen Pendiente; no se acredita una respuesta del proveedor ni se modifican runtime, Compose, secretos, corpus, dependencias o Git.
