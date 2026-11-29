# HealthCore — Hito 7: RAG & Knowledge Base — Plan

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


## Estado vigente — HC-RAG-COMPLIANCE-001

SDD e implementación por fases aprobados por el desarrollador.
[Decisión educativa](educational-scope-authorization.md) sustituye la evidencia
de revisión del personaje ficticio Claire para este alcance. No desactiva
gates ni concede autorización sanitaria real. B01 resuelto; B03 resuelto para
autorización educativa/admisión y mapa admin/technology/responsibleArea de
patientAccess. B04 autorizado para dependencias/configuración local/storage,
con versiones/packaging/privilegios por validar en F02. B02 mantiene discovery
técnico del servicio configurado; B05 se mide en sus fases.
G00 PASS para F01: corpus/arquitectura/configuración revalidados, autorización
educativa registrada, gateway LiteLLM 1.108.12 identificado y ambos modelos
exactos accesibles por HTTP 200. Vector finito de dimensión 1024 medido con
contenido educativo; generación no vacía. Límites máximos del catálogo
ausentes/null, retención/tratamiento no acreditados: limitaciones educativas,
sin PHI y pendientes técnicos en sus fases. F02 exige compatibilidad efectiva,
dimensión/perfil y Qdrant probado; F03–F09 conservan todos sus controles.
Condiciones de tratamiento/retención no verificadas se documentan como
limitaciones educativas, sin PHI ni proveedores externos no identificados.
Este estado prevalece sobre los estados históricos inferiores.

Fecha2026-11-28. Estado: **propuesta técnica pendiente de aprobación**. Implementación bloqueada por B01–B04 cuando sean precondición; B05 se resuelve mediante mediciones en su fase. Sólo se elaboran los tres SDD. [spec.md](spec.md) contiene60 requisitos y fuentes; [tasks.md](tasks.md) contiene33 tareas futuras pendientes. No crear infraestructura/modelos/colecciones ni instalar paquetes ahora.

PRECONDITION: CONTEXT.md reviewed and validated.

Baseline de descubrimiento: feature/rag-knowledge-base, HEAD09cc3ac; corpus 4 archivos no rastreados preexistentes; root CONTEXT hashd1c3541a4cad712cabc447d725d965fc10394234d08440e29969141bf94a5a98. Verificar hash antes de cada operación del plan; relectura completa ante cambios. Rutas/capacidades técnicas provienen del código, no de afirmaciones históricas de Memory Bank.

## 1. Arquitectura objetivo

~~~mermaid
flowchart LR
  Sources["docs/company-knowledge-base · cuatro fuentes educativas"] --> Setup["setup · parse/chunk/embed"]
  Setup --> Embed["embed · modelo dedicado"]
  Setup --> Qdrant["Qdrant · healthcore_knowledge"]
  Setup --> State["data/process · manifest/publicación"]
  User["Coordinador autenticado"] --> UI["Backoffice Next.js · /next/knowledge"]
  UI --> Proxy["Proxy api-core · allowlist + Bearer"]
  Proxy --> API["FastAPI central · POST /knowledge/query"]
  API --> Admission["Actor/política + admisión + límites"]
  Admission --> Query["query · pipeline instalado"]
  Query --> Retrieve["retrieve · perfil/top-k/threshold"]
  Retrieve --> Embed
  Retrieve --> Qdrant
  Retrieve --> State
  Query --> Generate["generate_answer · contexto no confiable"]
  Generate --> LLM["Modelo generativo distinto"]
  Generate --> Verify["Hechos/citas/salida segura"]
  Verify --> API
  API --> UI
  Eval["data/eval · gold y Recall@3/faithfulness"] --> Retrieve
  Eval --> Generate
~~~

Qdrant y adaptadores aún no existen. La API y Next son existentes; los 5 pasos RAG nuevos se implementan **una sola vez** como paquete de pipeline independiente de FastAPI, de modo que un agente futuro pueda importar retrieve/generate sin wrappers. La UI no recibe chunks, scores, vectores ni configuración de proveedores. No SQL de pacientes ni herramientas EHR; auth puede reutilizar maestros de área aprobados.

### Reutilización y límites

| Componente | Reutilizar | Adaptar / no asumir |
|---|---|---|
| FastAPI app/auth/errores | Actor/get_current_actor, require_capability, ErrorResponse, patrón router/Settings | Nueva política knowledge aprobada, schemas strict y sanitización422; no roles coordinator ya existentes. |
| Pipeline data/ | Convenciones pipelines/process/eval | No código RAG disponible; crear único paquete, no otra API. |
| Next AppShell/UI/tokens/Session | Marca, inputs/buttons/errors, JWT sólo memoria, cancel/session generation | Vista Knowledge y permiso de navegación; probe de login si nuevo rol limitado; no dark mode encontrado. |
| client/forward/types | Bearer, allowlist por snapshot, no-store, cuerpos acotados | Módulo knowledge, POST-read y budgets; preserve guards de mutaciones/telemetry. |
| pytest/Vitest/Playwright/Axe | Infra y pruebas de contrato existentes | Tests propios sin PHI, servicios aislados/opt-in; censo de OpenAPI48ops revisado. |
| Compose/Docker/uv | APIcentral, PostgreSQL conservado, SDKs vía uv/locks | Nuevo Qdrant autorizado, packaging de pipeline/corpus, mounts y root build context/ignore; no cambios en esta ejecución. |

## 2. Disposición futura de archivos

~~~text
docs/company-knowledge-base/                      # cuatro fuentes originales, sin reescritura
data/pipelines/knowledge/
  pyproject.toml                                 # paquete local healthcore-knowledge (propuesto)
  README.md / README.es.md
  src/healthcore_knowledge/
    __init__.py                                  # exports cinco funciones
    corpus.py / chunking.py                       # AST, unidades/procedencia
    config.py / runtime.py / errors.py             # contratos/settings/adapters lifecycle
    embeddings.py / vector_store.py               # proveedores dedicados y SDKQdrant directo
    indexing.py                                  # setup y CLI explícito
    retrieval.py / prompting.py / generation.py / admission.py
    pipeline.py                                  # query
  evaluation.py
  tests/test_{corpus,chunking,embeddings,indexing,retrieval,generation,rag,safety,evaluation}.py
data/process/rag-knowledge/                       # manifests/chunks/status derivados, no código
data/eval/test-queries.json                       # ≥8 preguntas/referencias frozen
data/eval/rag-knowledge-base/                     # calibración y reports separados
services/central-api/app/knowledge/{router,schemas,policies}.py
services/central-api/tests/test_knowledge_*.py
uis/backoffice/src/app/knowledge/page.tsx
uis/backoffice/src/features/knowledge/query-view.tsx
uis/backoffice/tests/knowledge.test.tsx / tests/e2e/knowledge.spec.ts
docs/rag/rag-design.md                            # sólo en implementación posterior
~~~

El syllabus sugiere chunking en data/process y tests/pipelines; las rutas son indicativas. Se propone código en data/pipelines según Rules04/README reales y tests junto al paquete como equivalente. No añadir código a data/process ni árbol API fuera de services. No crear pyproject/workspace raíz como supuesto implícito.

## 3. Arquitectura de corpus y chunking

### 3.1 Lectura/verificación

Allowlist fija4 basenames de spec§7; UTF-8; reject traversal/symlinks fuera de raíz. Comparar manifiesto/hashes originales académicos con fuentes actuales autorizadas. Revisar manualmente PHI/condiciones; el parser no corrige tarifas o textos. Corpus read-only para API/indexer; metadata usage_scope=educational en derivados, no frontmatter añadido a documentos originales.

Markdown AST mediante parser dedicado propuesto; agrupar bloques con encabezados/lead-ins originales y condiciones. Títulos, listas y tablas preservados; tabla conserva headers con filas semánticas y excepciones relacionadas. No cortar arbitrariamente por caracteres ni resumir fuentes con el modelo. Un bloque que exceda presupuesto del modelo requiere división semántica revisada o rechazo, no truncamiento que pierda reglas.

### 3.2 Segmentación candidata, no resultado medido

| Fuente | Unidades candidatas | Conteo candidato |
|---|---|---|
| insurance-coverage | US con aseguradoras/Medicare/Medicaid/self-pay; UK con NHS/pago privado/aseguradoras; verificación con facturación | 3 |
| appointment-policy | Reserva y disponibilidad; cancelación con cargo y exención juntos; recordatorios/reprogramación; revisión de repetidos no-shows/urgencias | 4 |
| referral-process | Los4 pasos del procedimiento interno completos; promedio11 días y no SLA; escalación5 días hábiles; referencia externa manual | 4 |
| new-patient-checklist | Los4 requisitos previos juntos; documentos que traer/condición de medicamentos; consecuencia de formulario no completado | 3 |

14 es una estimación de diseño. Medir conteos reales en F01 y registrar mínimo≥3 por fuente/≥12 total sin padding. Incluye el título/lead-in de origen cuando ayude a autosuficiencia; esa repetición se declara transformación derivada y conserva mapa a texto original. Si cambia chunking, actualizar versión y gold, no presentar expectativa como ejecución.

### 3.3 Identidad, metadatos y perfil

Embedding fingerprint = hash de proveedor/ID/versión, dimensión, normalizador/tokenización, métrica y cualquier transformación del vector. Corpus generation = hash de los 4(sourceID, sourceSHA) ordenados + chunker version + embedding fingerprint. No incluir modelo generativo: cambiar redacción no invalida embeddings si el perfil vectorial sigue idéntico.

PointUUID = UUIDv5(NAMESPACE_URL, serialization canónica(company, collection, generation, sourceID, sourceSHA, semanticAnchor, chunkIndex, embeddingFingerprint, chunkerVersion)). NAMESPACE_URL es identificador técnico estándar, no dato de negocio. **Incluir generation evita sobrescribir puntos de la versión publicada al construir la siguiente**. Mismo corpus/perfil genera mismosIDs; cambios producen una generación nueva.

Payload cumple spec§11. semantic_anchor y line ranges derivan de estructura original y se validan contra hash; section mantiene texto real, no sólo «chunk1». IDs de eval se resuelven desde unidades/sha al manifiesto, no se atan permanentemente a UUIDs físicos de una versión.

## 4. Almacenamiento, idempotencia y publicación

Única colección de conocimiento healthcore_knowledge; métrica Cosine **candidata**, sólo confirmar si compatible con el modelo descubierto. Dimensión medida y contrastada con catálogo. Verificar metadata de colección/perfil antes de upsert/query; colección ajena/incompatible no se recrea. Cambio de dimensión requiere diseño/backup/reindex y aprobación explícita; ni delete_collection ni «limpiar y recargar» automáticos.

Propuesta local para este pre-MVP: estado/locks/manifiestos en data/process/rag-knowledge, compartido entre API (read-only) y CLI(indexer autorizado). No añadir tabla/migración PostgreSQL para RAG ni punto de control falso con vector cero dentro de la colección de documentos. Los puntos siguen todos el payload de fuentes válidas.

1. setup valida config/corpus completo/seguridad y calcula generación/IDs.
2. Un lock de writer impide indexaciones competidoras. Upserts de generación candidata no tocan IDs publicados; éxito parcial permanece invisible.
3. Verificar payload/perfil, conteos por fuente/cobertura y puntos esperados. Ante fallo, no publicar.
4. Publicación adquiere lock exclusivo con deadline, escribe estado temporal, fsync/rename atómico y fija generación compatible completa.
5. Readers mantienen lock compartido y generación fijada durante query; filtro company+usage_scope+generation+profile. No se borran puntos de readers vivos.
6. Cleanup tras publicación sólo de puntos propios/generaciones obsoletas y sólo si esa operación está expresamente autorizada. Sin permiso, puntos viejos pueden quedar almacenados pero nunca recuperables; registrar deuda de cleanup.

Locks entre procesos/OS locales propuestos para Linux/macOS y filesystem local verificado, no garantía multi-host. API no recibe index-key ni escribe estado; indexer credencial separada; capacidad/tiempo de espera definidos por medición. Un deployment multinodo/replicas con almacenamiento distinto exige ADR adicional y bloquea esa promoción.

Un documento modificado hace stale el fingerprint de fuentes del índice antiguo; query comprueba los hashes de las4 fuentes autoritativas y no sirve hechos retirados. Si setup falla después de cambiar corpus, queda última instantánea recuperable para rollback, pero serving bloqueado por mismatch. Si falta un documento obligatorio, marcar estado no preparado y bloquear query; no publicar «corpus completo» con3 documentos. Restauración/revisión aprobada y nueva indexación completas restauran readiness. Limpieza por archivo retirado es operación aparte aprobada, sin borrar colecciones ajenas.

Repetición sin cambios no aumenta puntos ni generation. Fallo incierto de upsert admite repetición manual con mismosIDs; no UI de coordinador dispara indexación. Cache de embeddings de **políticas** puede proponerse después por fingerprint, no cache de queries/answers y sin saltar comprobación de integridad.

## 5. Pipeline de consulta

query valida propósito/input/feature y runtime compatible antes de proveedor; HTTP aplica Actor/política antes de query. retrieve/generate usados directamente por agentes futuros validan también input/context para no saltarse restricciones.

1. Fijar generación y comprobar corpus/perfil/readiness.
2. embed de pregunta con el mismo normalizador/modelo de indexing; list[float] finito y dimensión válida.
3. Consultar Qdrant con limit=k y filtros de generación/company/scope. Comparar scores localmente con score≥min_score para verificar inclusive exacto sin depender de una comparación desconocida del SDK.
4. Orden descendente, tie-break estable dentro de candidatos, payload normalizado/procedencia validada; no rellenar hits descartados. Menos de k o[] son válidos.
5. generate_answer compone instrucciones prioritarias/pregunta delimitada/chunks como datos no confiables. Contexto vacío también llama al generador para una abstención honesta. Índice caído/incompatible es error, no «no tenemos esa política».
6. Tono de coordinador; country evidence claro, exención no-show, billing desconocidos, citas de fuentes presentes, no diagnósticos ni historial. Si falta evidencia para parte de pregunta, explicitarla. No acceder links del corpus ni habilitar tools.
7. Validar salida no vacía, referencias y hechos críticos/condiciones; respuesta insegura no se publica como éxito. Guardas deterministas y revisión/eval aportan evidencia, no garantía universal contra alucinaciones. Context budget respeta unidades completas: no cortar una excepción para forzar entrada.
8. Revalidar hashes del corpus antes de publicar la respuesta: si una edición/borrado externo cambió fuentes mientras respondía el modelo, descartar la salida y fallar por índice stale. Liberar recursos/lock y devolver str. Router200{answer};errores tipados→detail seguro. Logs sólo metadata/counters. Los tests incluyen este cambio de fuente durante generación, no sólo reindexación bajo lock.

El modelo no recibe JWT, actorID, clínica, puntos/vector/score ni index-key. Qdrant devuelve campos internos que el generador usa como evidencia; el endpoint devuelve sólo texto generado y citas humanas. No conversación persistente, tool calling o recuperación duplicada en query.

## 6. Configuración y dependencias propuestas

| Configuración propuesta | Propósito / valor actual |
|---|---|
| RAG_ENABLED | Opt-in serving, False por defecto. No habilita indexación automática. |
| RAG_CORPUS_DIR / RAG_INDEX_STATE_DIR | Rutas autorizadas de corpus y estado derivados, montadas coherentes en CLI/API. |
| RAG_QDRANT_URL / collection | Servicio privado Qdrant por definir; collection constante healthcore_knowledge. Un ejemplo local future puede ser http://qdrant:6333 si se aprueba esa configuración, no servicio observado. |
| RAG_QDRANT_QUERY_API_KEY / RAG_QDRANT_INDEX_API_KEY | SecretStr separados, sólo lectura vs operador; verificar soporte/version y privilegios antes de activar. |
| LLM_API_URL | Existente en .env raíz; URL del servicio común de modelos. Se comprobó que es HTTP(S) absoluta y sin credenciales en URL/query/fragment; su valor no se publica. Verificar protocolo y rutas antes de construir adaptadores. |
| LLM_API_KEY | Existente/no vacía en .env raíz; SecretStr sólo servidor, usada para el servicio de embeddings y generación. No publicar, copiar a documentos, incorporar a fingerprint ni compartir con JWT/Qdrant. |
| EMBEDDING_MODEL | Existente/no vacío en .env raíz; selector dedicado y único de embed(), idéntico para chunks y preguntas. Identificador distinto de LLM_MODEL comprobado; valor no copiado. |
| LLM_MODEL | Existente/no vacío en .env raíz; selector de generación en generate_answer(), sin reutilizarlo para embeddings ni cambiarlo por un modelo de ejemplo. |
| Metadatos de proveedor/versiones/capacidades | Descubrir a partir del servicio configurado y su documentación/pruebas; no nuevos selectores de modelos ni claves de API paralelas. |
| RAG_EMBEDDING_DIMENSION, RAG_DISTANCE_METRIC, RAG_NORMALIZER_VERSION | Dimensión/métrica medidas; Cosine candidato, no elección aprobada. |
| RAG_RETRIEVAL_K / RAG_MIN_SCORE | k=5 del contrato; min_score requerido medido/calibrado. No umbral numérico definido aquí. |
| RAG_MAX_QUESTION_CHARS/BYTES, RAG_MAX_CONTEXT_TOKENS, RAG_MAX_ANSWER_TOKENS | Límites derivados de APIs/model/proxy y pruebas; pendientes, no asumir tokens universales. |
| RAG_EMBEDDING_TIMEOUT, RAG_QDRANT_TIMEOUT, RAG_GENERATION_TIMEOUT, RAG_REQUEST_TIMEOUT, RAG_MAX_CONCURRENCY, RAG_INDEX_LOCK_TIMEOUT | Budgets/capacidad explícitos a medir, coherentes con10s/15s actuales o excepción aprobada. Ausentes impiden activación. |

Las cuatro variables de modelos son existentes y su uso está decidido por el usuario; no se crean ni modifican aquí. Los demás parámetros RAG/Qdrant de la tabla son propuestas, no variables ya creadas. URLs validadas contra proveedor/host aprobado, sin user-info/query arbitraria; TLS fuera sandbox local según revisión, ninguna URL procede de pregunta/chunk. Secretos por canal seguro/entorno, no prompts ni Git. Demo sólo corpus educativo; ausencia de configuración puede deshabilitar RAG pero no romper API existente.

La selección ya está fijada por S5 y .env; no buscar otros IDs de modelos, nuevos proveedores ni nuevas claves como requisito de discovery. B02 conserva únicamente la verificación de protocolo/rutas, acceso efectivo y capacidades/versiones/dimensión/límites del servicio configurado. No se han realizado solicitudes al proveedor ni comprobaciones de coste/entitlement con la credencial.

Dependencias nuevas **propuestas**: qdrant-client SDK directo, markdown-it-py para AST y httpx como prod para llamadas directas si la API del proveedor permite. Versiones por verificar/aprobar y bloquear en uv.lock antes de instalar. No añadir otro FastAPI, LangChain, LlamaIndex, LangGraph, framework RAG o paquetes de otro proyecto. Si proveedor exige SDK específico, evaluar sustitución de adaptador y dependencia concreta, no instalar varios SDKs por defecto.

## 7. Integración de paquete, API, UI y contenedor

### Carga de las cuatro variables existentes

La configuración del pipeline mapea exactamente LLM_API_URL, LLM_API_KEY, EMBEDDING_MODEL y LLM_MODEL. El endpoint y la clave son comunes al servicio de los dos adaptadores; su modelo se distingue en cada llamada. No mantener una segunda configuración externa de modelos con prefijo RAG_. Validar campos no vacíos, URL del servicio y modelos distintos; falla segura sin defaults de ejemplo ni cambio automático de modelo.

El .env raíz es la fuente existente. El Settings actual de la API lee .env desde el directorio de trabajo, y Compose todavía no inyecta estas cuatro variables al backend: la implementación futura debe pasarlas explícitamente al runtime de backend/CLI y mapear sus nombres, sin copiar secretos a services/central-api/.env ni depender accidentalmente del cwd. Compose las inyectará sólo al backend o al operador de indexación autorizado, nunca a frontend/backoffice/browser. No incluir .env en contextos de build o imágenes.

Para procesos locales lanzados desde la raíz, el mecanismo explícito previsto es uv run --env-file .env --project services/central-api ...; no ejecutar ahora. En tests unitarios/CI, inyectar valores sintéticos/mocks y no cargar .env real. Descubrir rutas/protocolo del servicio existente para embeddings/generación; no concatenar rutas supuestas a LLM_API_URL. La clave nunca forma parte del prompt, logs, perfiles o archivos de evidencia.

### 7.1 Packaging explícito

Proponer paquete healthcore-knowledge con import healthcore_knowledge bajo data/pipelines/knowledge/src/. Dependencia local de central-api via uv source path ../../data/pipelines/knowledge, registrada en pyproject y lock existentes. El entorno autoritativo sigue siendo el proyecto uv de central-api; no ejecutar uv sync en raíz sin pyproject ni crear workspace raíz para ocultar imports.

SDKs viven en ese paquete, pipeline sin imports app/FastAPI; API importa query y traduce excepciones. CLI explícita candidata healthcore-knowledge-index usa setup, misma instalación/versiones sin repetir código. Dependencias del paquete no se duplican manualmente en varias implementaciones.

Docker actual sólo copia app y context central-api; un path-source afuera no existe dentro de imagen. Opción propuesta: context del backend raíz del monorepo, dockerfile services/central-api/Dockerfile, WORKDIR /workspace/services/central-api, COPY selectivo del proyecto y data/pipelines/knowledge. Crear/revisar root .dockerignore para .env/secretos/.git/.venv/node_modules/raw y demás archivos ajenos antes de enviar contexto al builder. Ajustar export de uv para locales y sync frozen; no requirements locales rotos ni hacks sys.path. Sólo contexts de backend/db-init/test afectados; website conserva su contexto.

Corpus local autoritativo se monta read-only en CLI/API a /workspace/docs/company-knowledge-base; estado/lock read-only en API y escribible sólo por indexer. No cambiar volumen PostgreSQL existente ni migraciones. Config/infra/storage son protegidos: B04 y autorización concreta antes de edits/builds. Tests de imagen verifican archivos/imports/export/arranque y ausencia de secretos. No copiar corpus mutable sólo en imagen y luego afirmar que una eliminación de la fuente local se detecta.

### 7.2 FastAPI

app/knowledge/router.py único POST. Request/schema strict, ErrorResponse reutilizado, body limit antes de parse, redacción específica de RequestValidationError (evitar input de Pydantic) sin cambiar handlers de rutas actuales. Get_current_actor y capability/política aprobadas antes de cualquier proveedor. No bootstrapQdrant ni setup en lifespan.

Las cinco firmas son sync; async route usa threadpool/limiter aprobado, clients reutilizados con thread-safety verificada. Capacity/timeouts finitos y cancel response al disconnect. Cancelar HTTP no garantiza matar worker síncrono: upstream deadline y descarte de salida tardía son necesarios. /health y /status existentes permanecen independientes.

### 7.3 Auth/Next/proxy

Nueva capacidad knowledge: query es propuesta, no existe. Alternativas: roles actuales con política contextual patientAccess, o rol dedicado. No asignar automáticamente a direction/inventory ni otorgar Management para resolver login. Decidir B03 con tech lead/Claire; si se usa responsibleArea existente, su connect probe ya tiene permisos actuales, pero revisar privilegios totales. Un rol nuevo knowledge-only necesita probe revisado y no debe disparar LLM para «comprobar login» ni añadir endpoint público extra sin decisión.

AppRouter /next/knowledge, PageHeader/textarea/Button/Field/Error patrones existentes y AppShell permiso aprobado. Pregunta/respuesta sólo memoria del componente; clear en401/disconnect/reload; no query params ni browser storage. Form manual, loading anunciado, error distinto, guard contra doble submit. Respuesta como texto React inerte; no dangerouslySetInnerHTML. UI explica uso educativo/no datos personales sin detalles de SDK/modelos.

Actualizar contracts/openapi.json/generated/types revisados y allowlist exacta knowledge/query POST en forward, sin auth/tokens ni expansiones a otros módulos. Semántica de client POST-read para esa ruta: cancelación y errores de consulta, reintento manual, sin consejo «consulta historial de mutaciones». Mantener uncertain-write/retries prohibidos de todas las writes reales. No usar useQuery de GET ni useMutation sin adaptar mensajes/control de esta lectura con POST.

Los timeouts10s(proxy)/15s(browser) son evidencia, no SLA. Medir RAG antes de decidir conservarlos o aprobar un budget específico por ruta. Pruebas para rutas ajenas demuestran preservación. Proxy cache private/no-store y no cookies/tokens en upstream response. Dark theme condicional: tokens.css actual tiene sólo paleta clara, variable dark es color, no modo oscuro.

### 7.4 Compose y CI/CD

Añadir Qdrant sólo tras autorización, con versión pin verificada, network/volumen aislados y credenciales con separación query/index. No Qdrant Cloud automático; requiere revisión proveedor/ubicación. No borrar colección/volúmenes previos ni tocar SQL. Indexer es comando explícito del pipeline, no segunda API ni startup de backend.

No workflows .github observados. Plan inicial: tests offline con uv del proyecto y pnpm, comandos reproducibles. CI nuevo es propuesta protegida que requiere aprobación separada; no inventar jobs existentes. Health/telemetría mantienen contratos1.3.0 y48 operaciones hasta añadir conocimiento; no crear evento RAG en catálogo de39 tipos sin alcance específico.

## 8. Evaluación y pruebas

| Nivel | Casos / fuentes / destino previsto |
|---|---|
| Corpus/parser offline | Igualdad bytes, 4allowlisted, faltas/traversal/tablas/listas/excepciones, cobertura y≥3; package tests/test_corpus.py, test_chunking.py. |
| Embeddings/store offline | Un modelo dedicado/perfil, vector finito/dimension, two models, Qdrant incompatible/normalización; test_embeddings.py, test_vector_store.py. |
| Index offline y sandbox | Dos runs iguales, modified/removed, IDs/generation, no partialpublish, locks, GC scope; test_indexing.py y recursos Qdrant de prueba explícitos. No colecciones existentes. |
| Retrieval/generation/query offline | k/min_score inclusivo, 0/menosk, SDK normalized, no-context generado, 1+1, providererrors/provenance, citas/facts, injection; test_retrieval.py, test_generation.py, test_rag.py, test_safety.py. |
| FastAPI/Auth offline |401/403precall, strict request/413/422 sanitizados, 200answer/503, privateheaders, no auto setup, threadcapacity,/health; central-api/tests/test_knowledge_*.py y regresión existente. |
| Backoffice unit/E2E | Double submit, loading, error, POST-read guards/logout/late responses, HTML inert, contractsallowlist, tokens/fields no storage/URLs; Vitest/Playwright/Axe y mismos anchos de tests existentes. |
| Retrieval eval real opt-in | Dataset≥8/balanced, frozen sha/anchors→IDs, rank afterthreshold, Course Recall@3≥0.80; calibración aparte, no mocks como score final. |
| Generation eval real opt-in | Facts de D1–D4, USA/UK, no-show Medicare/Medicaid, exact24h, average11d vs SLA, 5businessdays, unknownbilling/no-context/injection; review humana+guards; noPHI. |
| Imagen/integración | uv localpackage frozen/build/import, constraintspointer/mount/corpus, APIproxybudgets, Nginx/config, no secretos y preservación de app existente. |

Cada RAG-TEST-nnn en spec verifica su aceptación concreta; los niveles anteriores indican cómo ejecutarlo. Unit tests de proveedores **sin red en CI**; integration/eval reales requieren flag, opt-in, credenciales aprobadas y recursos aislados. Preguntas/fixtures sólo políticas o marcadores redactados, nunca expedientes simulados.

Recall@3 fórmula exacta y casosE01–E08 en spec§16; conservar≥2 por documento, calibración separada y gold revisado por humano contra fuente. Candidatosmin_score se miden con modelo/métrica fijados; no umbral mágico0.x. Si falla acceptance, fase bloqueada; cambiar parámetros requiere nuevo protocolo/versión de evaluación, sin alterar gold para pasar. Multisource-evidence coverage y Recall clásico adicionales no sustituyen Course Recall.

Faithfulness obligatoria: revisión de afirmaciones/citas contra evidencia recuperada. No cargos al programa exempt, no insurer inventada, pais/condiciones explícitos. Todas las facts críticas de batería deben sostenerse; report de outputs educativos revisados separado de logs de usuarios, no conversaciónpersistente. No se puede probar inmunidad universal mediante unos casos: documentar limitaciones.

Observabilidad permitida: etapas/duración, count hits/count chunks, error code, fingerprint/indexgeneration sin texto ni identidad. Modelprovidertraces/payload debug desactivados. Rendimiento: medir por fase/end-to-end y muestras, carga, setupwarm/cold, hardware/provider/version; report mediana/percentiles sólo con N y método. No target inventado de disponibilidad/latencia/coste.

Comandos futuros indicativos, una vez paquete/dependencias aprobados:

~~~sh
uv run --project services/central-api python -m pytest data/pipelines/knowledge/tests
uv run --project services/central-api python -m pytest services/central-api/tests
uv run --env-file .env --project services/central-api healthcore-knowledge-index
pnpm --dir uis/backoffice types:check
pnpm --dir uis/backoffice typecheck
pnpm --dir uis/backoffice test
~~~

CLI aún no existe; estos comandos no se han ejecutado. E2E/build/eval sólo tras preparar sandbox; colección healthcore_knowledge dentro de instanciaaislada. No ejecutar pytest/app contra PostgreSQL compartido para «validar el RAG».

## 9. Decisiones arquitectónicas

| ID / estado | Problema | Opciones | Solución candidata y justificación | Consecuencias / aprobación necesaria |
|---|---|---|---|---|
| ADR-RAG-01 — Propuesta | Ubicar pipeline sin duplicación | Copiar enapp; package enpackages; package de pipeline endata | Un package healthcore_knowledge en data/pipelines/knowledge, coherente conRules04 y S3rutasindicativas | Instalar pathdependency conuv/build explícito; approvalB04.No segundo backend. |
| ADR-RAG-02 — Propuesta | Preservar reglas cortas/listas sin cortes | Fixedchars; LLMchunking; AST+bundles | ASTMarkdown+unidades/manualruleset revisable para4fuentes | Parserdependency pendiente;≥3 cada fuente ycoverage, paddingprohibido; conteos medidos. |
| ADR-RAG-03 — Aprobada para selección/configuración por instrucción S5 | Reutilizar modelos y acceso existentes | Leer .env o introducir selectores/credenciales paralelos | Usar LLM_API_URL y LLM_API_KEY comunes; EMBEDDING_MODEL en embed y LLM_MODEL en generación, con IDs distintos | Configuración elegida explícitamente; .env no se modifica ni se replica. Compatibilidad/versiones/dimensión/contexto siguen pendientes; no implica aprobación del SDD completo ni de activar llamadas reales. |
| ADR-RAG-04 — Propuesta | Distancia/threshold | Cosine/Dot/Euclid segúnmodelo | Cosine candidato, confirmado sólo conmodelo/doc/eval; threshold calibrado | No dimensión/min_score inventados; nuevo perfil exige reeval. |
| ADR-RAG-05 — Propuesta | Actualizaciones seguras e idempotencia | Clear/reload; upsert sameIDs in-place; generation+locks | UUIDv5 inclui generación+staging+publicationpointer+filters | Estado/lockinglocal autorizado; tests failpoints; GC propio aprobado. No recreateauto. |
| ADR-RAG-06 — Propuesta | Instalar módulo fuera del Dockercontext | sys.path hacks; duplicar código; rootcontextselectivo | uvpackage local y root backendbuildcontext conCOPY/ignoreselectivos | Config/infra protegidos; local lock/export/image revisados; migraciones SQL no necesarias. |
| ADR-RAG-07 — Pendiente | Identidad de coordinador | Existingrole/área; rol nuevo knowledge-only | Elegir mapmínimo contechlead/Claire; existingresponsibleArea patientAccess es candidato | B03; SessionProviderprobe yprivilegios actuales requierenreview; no roles autoaprobados. |
| ADR-RAG-08 — Propuesta | Syncfuncs en ASGI y timeoutactual | Bloquearloop; async cambiarcontrato; boundedthreadworker | Mantener syncfuncs y threadpool+budgets/capacity | Medirlímites yclientthreadsafe; cancelnoinstantkill; excepción proxybudget necesita aprobación. |
| ADR-RAG-09 — Propuesta | POST lectura tratado como mutación | Reusar useMutation literalmente; newclientduplicate; extendclientscoped | Reusar client/proxy con semántica query sólo ruta knowledge | Preservar safetyrealwrites; retriesmanual; testsídeno historialmutación. |
| ADR-RAG-10 — Propuesta | No-context/hallucination/injection | Returnrawhits; fallbackfacts; groundedgeneration+abstention | LLMsiempre pararespuesta normal, incluso[]; guardfacts/citas, dato no instruction | Sin pipeline redundante; providerfail503; reviewhumana, ningunagarantíauniversal. |
| ADR-RAG-11 — Propuesta | Métrica del curso ambigua con multirelevancia | Recallclásico; hitfraction; mezclar | Course Recall@3=hitfraction, extras separado | Criterio≥0.80 explícito; N/gold/frozenreport; audit reproducible. |
| ADR-RAG-12 — Propuesta | Ubicación/conservación/costo | Qdrantlocal; Cloud; managed SQLextra | Localisolated educativo por defecto, sinCloud automático | Provider/privacy/keys/versiones B03/B04; nohealthdata ni promociónreal. |

Ningún ADR se aprueba por la mera creación de este plan. ADR-RAG-03 queda aprobado únicamente respecto a la selección y nombres de configuración por la instrucción explícita S5 del usuario; los demás ADR y la implementación mantienen su estado pendiente/propuesto. Restricciones impuestas porS0/S3/S4 (collection, funciones, API,≥3,≥8,≥0.80, sin frameworks) son requisitos del ejercicio, no permiso de instalar/crear/modificar protegidos.

## 10. Riesgos y resolución

| Riesgo | Mitigación / gate |
|---|---|
| Alucinación/evidencia parcial | Unidades completas, threshold/calibración, abstención, citas/guards/review humana; G04/G07. |
| Chunking corta condiciones | Bundles list/table/cargos+exenciones; coverage/fixtures; G01. |
| Threshold o perfil obsoleto | Fingerprint ycolecciónverificados, dimensiónmedida, goldfrozen, reevalmodelchange; G02/G03/G07. |
| Injection/PHI/secret leak | Corpusreview, admisión, contextdata, notools, no logs, providerapproval; G00/G04/G05. |
| Duplicate/stale/partialpublication | GenerationIDs, locks, pointeratomics, hashcheck/removeblock, GC autorizado; G02. |
| Runtime no empaqueta data/corpus | uvpathsource correcto, rootcontextignore/COPY, mounts eimport/image tests; G02/G05. |
| Coordinator no conecta o recibe demasiados permisos | B03 mapa de roles yloginprobe; no broadgrants pararesolverUX; G05/G06. |
| Proxy timeout/clientwrite semantics | Medirbudget, POSTquery-onlyclassification, cancel/manualretry, preserveexistingwrites; G05/G06. |
| Proveedor externo/version/coste desconocidos | B02 compatibilidad del servicio configurado, versiones y budgets; B03 privacidad; no llamadas reales sin autorización. |
| Falsopass offline/CI | Mocktests no evalreal; instanciasaisladas, goldrevisado, counters/reports, separar docPASS de runtime; G07/G09. |
| Discrepancia briefing vs policy | Políticas educativas segúndocumento, no implementarreservas/EHR; exact24h/DocumentoA se mantienen inciertos, no cambiar fuentes. |

## 11. Gates de implementación secuencial

Todos requieren PRECONDITION literal y hash actual del contexto; si cambia una fuente relevante, reabrir gates correspondientes. Bloqueo crítico impide fases dependientes; la aprobación del SDD no aprueba automáticamente modificación de auth/storage/CI/env/deploy ni operaciones destructivas.

| Gate / fase | Entrada | Salida verificable |
|---|---|---|
| G00 / F00 | Sólo discoveryread/doc autorizado | Contexto/fuentes/arquitectura verificados, configuración .env prescrita validada y scopes/ADR revisados; SDD y cambios futuros autorizados. B01–B04 resueltos en su alcance, no valores medidos aún inventados. |
| G01 / F01 | G00 aprobados para corpus/parser | Cuatro fuentes íntegras, noPHI, bundles/coverage,≥3 cadauna yparserunitPASS; originales intactos. |
| G02 / F02 | G01 y autorización deps/infra/storage/provider | Packageimport/image, modeldimension/perfil, Qdrantcompatible, setuprepeat/update/remove/failpoints/locks/keysPASS; no index startup. No pasar conmodelo ocollection desconocidos. |
| G03 / F03 | G02 | retrievecontract/thresholdcandidate yfallos/[] probados; evalharness/split definidos. No afirmarthreshold final antesG07. |
| G04 / F04 | G03 y revisión admisión/provider | Prompt/data boundaries, generate grounded/no-context, query1+1, safety/mocksPASS; sin PHI/tooling/cachesdeconsulta. |
| G05 / F05 | G04 y mapa de roles/contratoautorized | HTTPschemas/errors/auth/private/capacity/health/regresiónPASS; budgets medidos aprobados paraUI. |
| G06 / F06 | G05 | UI/proxy/types/POST-read/session/reflow/loadingerrors/duplicatesPASS; sin broadpermission ni nuevofrontend. |
| G07 / F07 | G06 y credenciales/instancias/dataset gold approved | Recallcourse≥0.80 enholdoutfrozen, faithfulness/negativesPASS, rendimiento yfailure/reindexreports reales. No mocks como evidenceKPI. |
| G08 / F08 | G07 | rag-design yREADME bilingües reflejanparámetrosreales/reproducción/risks; no placeholders presentados comofinal. |
| G09 / F09 | G08 | TodosREQ/AC evidenciados, validate-delivery válido, commits/PR autorizados ysign-offtechlead. Producción no aprobada por gate. |

## 12. Cobertura requisito → fases/tareas

Ningún requisito queda sólo en la revisión final. Los casos de aceptación por requisito son RAG-TEST-nnn de spec; las tareas siguientes producen su implementación/evidencia.

| Requisito | Fases de construcción | Tareas |
|---|---|---|
| [RAG-REQ-001](spec.md#rag-req-001) | F00, F01, F02 | RAG-T00-02, RAG-T01-01, RAG-T01-03, RAG-T02-04 |
| [RAG-REQ-002](spec.md#rag-req-002) | F01 | RAG-T01-02, RAG-T01-03 |
| [RAG-REQ-003](spec.md#rag-req-003) | F02, F07 | RAG-T02-04, RAG-T07-04 |
| [RAG-REQ-004](spec.md#rag-req-004) | F02, F03 | RAG-T02-02, RAG-T03-01 |
| [RAG-REQ-005](spec.md#rag-req-005) | F03, F07 | RAG-T03-01, RAG-T07-02 |
| [RAG-REQ-006](spec.md#rag-req-006) | F04, F07 | RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-007](spec.md#rag-req-007) | F04, F07 | RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-008](spec.md#rag-req-008) | F04, F07 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-009](spec.md#rag-req-009) | F04, F07 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-010](spec.md#rag-req-010) | F04, F07 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-011](spec.md#rag-req-011) | F05, F06 | RAG-T05-02, RAG-T06-02 |
| [RAG-REQ-012](spec.md#rag-req-012) | F03, F04, F05, F07 | RAG-T03-03, RAG-T04-03, RAG-T05-02, RAG-T05-03, RAG-T07-04 |
| [RAG-REQ-013](spec.md#rag-req-013) | F03, F07 | RAG-T03-02, RAG-T07-01, RAG-T07-02 |
| [RAG-REQ-014](spec.md#rag-req-014) | F00, F01, F04, F07 | RAG-T00-02, RAG-T01-01, RAG-T01-03, RAG-T04-01, RAG-T07-03 |
| [RAG-REQ-015](spec.md#rag-req-015) | F00 | RAG-T00-01 |
| [RAG-REQ-016](spec.md#rag-req-016) | F01, F02 | RAG-T01-02, RAG-T01-03, RAG-T02-04 |
| [RAG-REQ-017](spec.md#rag-req-017) | F02 | RAG-T02-03 |
| [RAG-REQ-018](spec.md#rag-req-018) | F00, F01, F02, F03, F07, F08 | RAG-T00-02, RAG-T01-01, RAG-T01-02, RAG-T01-03, RAG-T02-03, RAG-T03-01, RAG-T07-01, RAG-T08-01 |
| [RAG-REQ-019](spec.md#rag-req-019) | F02, F07 | RAG-T02-04, RAG-T07-04 |
| [RAG-REQ-020](spec.md#rag-req-020) | F02, F03, F07, F08 | RAG-T02-04, RAG-T03-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-021](spec.md#rag-req-021) | F02, F03, F07, F08 | RAG-T02-02, RAG-T02-03, RAG-T02-04, RAG-T03-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-022](spec.md#rag-req-022) | F02 | RAG-T02-03, RAG-T02-04 |
| [RAG-REQ-023](spec.md#rag-req-023) | F02, F03, F07, F08 | RAG-T02-04, RAG-T03-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-024](spec.md#rag-req-024) | F02, F07 | RAG-T02-02, RAG-T07-02 |
| [RAG-REQ-025](spec.md#rag-req-025) | F00, F02, F07, F08 | RAG-T00-04, RAG-T02-01, RAG-T02-02, RAG-T07-02, RAG-T08-01 |
| [RAG-REQ-026](spec.md#rag-req-026) | F03 | RAG-T03-01 |
| [RAG-REQ-027](spec.md#rag-req-027) | F03, F07, F08 | RAG-T03-01, RAG-T03-02, RAG-T07-02, RAG-T08-01 |
| [RAG-REQ-028](spec.md#rag-req-028) | F04, F07 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-029](spec.md#rag-req-029) | F04, F07 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-030](spec.md#rag-req-030) | F04, F07 | RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-031](spec.md#rag-req-031) | F04, F07 | RAG-T04-01, RAG-T07-03 |
| [RAG-REQ-032](spec.md#rag-req-032) | F01, F04, F07 | RAG-T01-02, RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-033](spec.md#rag-req-033) | F01, F04, F07 | RAG-T01-02, RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-034](spec.md#rag-req-034) | F01, F04, F07 | RAG-T01-02, RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-035](spec.md#rag-req-035) | F00, F04, F05 | RAG-T00-03, RAG-T04-03, RAG-T05-02 |
| [RAG-REQ-036](spec.md#rag-req-036) | F06 | RAG-T06-01, RAG-T06-03 |
| [RAG-REQ-037](spec.md#rag-req-037) | F06 | RAG-T06-01, RAG-T06-02, RAG-T06-03 |
| [RAG-REQ-038](spec.md#rag-req-038) | F06 | RAG-T06-01, RAG-T06-02, RAG-T06-03 |
| [RAG-REQ-039](spec.md#rag-req-039) | F00, F06 | RAG-T00-03, RAG-T06-02, RAG-T06-03 |
| [RAG-REQ-040](spec.md#rag-req-040) | F08 | RAG-T08-01, RAG-T08-02 |
| [RAG-REQ-041](spec.md#rag-req-041) | F00, F05, F06 | RAG-T00-05, RAG-T05-01, RAG-T05-03, RAG-T06-02 |
| [RAG-REQ-042](spec.md#rag-req-042) | F05 | RAG-T05-02, RAG-T05-03 |
| [RAG-REQ-043](spec.md#rag-req-043) | F00, F04, F05, F07 | RAG-T00-05, RAG-T04-01, RAG-T05-01, RAG-T07-03 |
| [RAG-REQ-044](spec.md#rag-req-044) | F04, F05, F07, F08 | RAG-T04-03, RAG-T05-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-045](spec.md#rag-req-045) | F05, F06, F07 | RAG-T05-02, RAG-T05-03, RAG-T06-02, RAG-T07-04 |
| [RAG-REQ-046](spec.md#rag-req-046) | F00, F02, F03, F04, F05, F06, F07, F08 | RAG-T00-04, RAG-T02-01, RAG-T03-03, RAG-T04-03, RAG-T05-03, RAG-T06-02, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-047](spec.md#rag-req-047) | F04, F05, F07 | RAG-T04-03, RAG-T05-02, RAG-T05-03, RAG-T07-04 |
| [RAG-REQ-048](spec.md#rag-req-048) | F00, F02, F03, F04, F05, F07, F08 | RAG-T00-05, RAG-T02-04, RAG-T03-03, RAG-T04-03, RAG-T05-02, RAG-T05-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-049](spec.md#rag-req-049) | F00, F02, F08 | RAG-T00-03, RAG-T00-05, RAG-T02-01, RAG-T08-02 |
| [RAG-REQ-050](spec.md#rag-req-050) | F01, F03, F04, F05 | RAG-T01-03, RAG-T03-01, RAG-T04-02, RAG-T05-03 |
| [RAG-REQ-051](spec.md#rag-req-051) | F03, F07, F08 | RAG-T03-02, RAG-T07-01, RAG-T07-02, RAG-T08-01 |
| [RAG-REQ-052](spec.md#rag-req-052) | F00, F03, F07, F08 | RAG-T00-04, RAG-T03-02, RAG-T07-01, RAG-T07-02, RAG-T08-01 |
| [RAG-REQ-053](spec.md#rag-req-053) | F04, F07 | RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-054](spec.md#rag-req-054) | F07, F08 | RAG-T07-04, RAG-T08-01 |
| [RAG-REQ-055](spec.md#rag-req-055) | F00, F02, F03, F07, F08 | RAG-T00-05, RAG-T02-03, RAG-T02-04, RAG-T03-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-056](spec.md#rag-req-056) | F00, F02, F08 | RAG-T00-03, RAG-T00-05, RAG-T02-01, RAG-T08-02 |
| [RAG-REQ-057](spec.md#rag-req-057) | F00, F01, F08 | RAG-T00-02, RAG-T01-01, RAG-T01-02, RAG-T01-03, RAG-T08-01 |
| [RAG-REQ-058](spec.md#rag-req-058) | F06 | RAG-T06-01, RAG-T06-03 |
| [RAG-REQ-059](spec.md#rag-req-059) | F00, F05, F06 | RAG-T00-03, RAG-T05-01, RAG-T05-02, RAG-T05-03, RAG-T06-02, RAG-T06-03 |
| [RAG-REQ-060](spec.md#rag-req-060) | F00, F05, F08 | RAG-T00-01, RAG-T00-05, RAG-T05-01, RAG-T08-02 |


## 13. Bloqueos y primera tarea posterior a aprobación

Fuentes obligatorias disponibles y verificadas; ninguna ausencia documental inventada. B01 aprobación, B03 permisos/privacidad y B04 dependencias/build/storage siguen pendientes; B02 ya tiene modelos/configuración fijados y mantiene pendiente sólo la compatibilidad técnica del servicio; B05dim/threshold/budgets se resuelve al medir y bloquea runtime incompatible en su fase. Decisiones propuestas no se marcan aprobadas.

Primera tarea ejecutable tras aprobar SDD: **RAG-T00-01**, revalidar contexto/SHA/HEAD/branch y congelar baseline; seguida por RAG-T00-02/03 que reutilizan esta evidencia sin confiar sólo en conversación. Primer trabajo técnico de modelos aún no resuelto: RAG-T00-04 verificar carga de las cuatro variables existentes y protocolo/capacidades/límites del servicio configurado sin pedir claves en prompts ni volver a elegir modelos. No empezar API/UI/colección mientras el gate de su fase tenga bloqueos.

Revisión documental actual se registra en tasks§validación, sin ejecutar código RAG ni medirRecall. El prompt pide detenerse al entregar estos tres documentos para aprobación.
