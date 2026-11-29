# HealthCore — Hito 7: RAG & Knowledge Base — Especificación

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


## Estado vigente — autorización educativa 2026-11-28

El SDD y la implementación por fases están aprobados por el desarrollador.
[HC-RAG-COMPLIANCE-001](educational-scope-authorization.md) registra la
autorización interna de admisión/proveedores para contenido educativo. Claire
Whitfield es ficticia; no se atribuye revisión externa ni certificación real.
Esta actualización sustituye el estado histórico pendiente del texto inicial
y adapta las referencias a revisión Claire únicamente para este ejercicio.
Los 60 REQ, controles de seguridad, contratos y gates técnicos permanecen.
Mapa de acceso aprobado: admin, technology y responsibleArea de patientAccess.
El resto de permisos debe preservarse. G00 PASS con evidencia de discovery
y autorización educativa; F01 habilitada. La aprobación no acredita el
pipeline/endpoint/UI ni métricas RAG de fases posteriores.

Fuente S6: instrucción del desarrollador que aprueba SDD e implementación,
dependencias uv fijadas, configuración local/Qdrant/API/UI/permisos y pruebas.
Fuente S7: HC-RAG-COMPLIANCE-001 del responsable del proyecto educativo.
S7 aporta evidencia para RAG-REQ-001/014/025/028/031/038/041/043/044/045/
048/049/055/056/057/060; no reemplaza sus aceptaciones técnicas.
IDs de modelos, gateway, tratamiento/retención conocidos y límites se registran
en la decisión vinculada; no se copia la clave ni se cambian modelos.
El historial documental inferior conserva la evidencia de entregas anteriores.

Fecha: 2026-11-28. Estado: **SDD propuesto, pendiente de aprobación**. Este documento define capacidades futuras; no acredita un RAG implementado. La entrega actual modifica únicamente spec.md, plan.md y tasks.md. No crea colecciones, instala dependencias, cambia aplicaciones/Compose/auth/secretos/migraciones ni crea commits o PR.

Lectura completa inicial de CONTEXT.md realizada. Copia verificada: SHA256 d1c3541a4cad712cabc447d725d965fc10394234d08440e29969141bf94a5a98. Antes de cada operación de esta elaboración se comprobó ese hash. El gate se repite en cada tarea futura; un cambio exige lectura completa y reevaluación. Checkout observado: feature/rag-knowledge-base, HEAD09cc3ac3ef827b11c3e7d2255bae4a17a43c1af8. Esa rama ya existía al iniciar; no se cambió durante esta entrega. Corpus local preexistente no rastreado, conservado íntegro. Syllabus limpio en161ac4e0ae0e4285ee1423aadf438cc79b108c73.

## 1. Propósito

Definir un RAG modular que permita a coordinadores consultar políticas y procedimientos educativos de HealthCore con respuestas claras, empáticas, profesionales y sustentadas en documentos. [plan.md](plan.md) define alternativas/diseño/gates; [tasks.md](tasks.md) define tareas pendientes con trazabilidad.

## 2. Problema de negocio

HealthCore opera 12 clínicas, 9US/3UK, bajo marcos distintos HIPAA/UK GDPR. El contexto del Hito7 describe 8 coordinadores bajo Priya Nair que repiten consultas de seguros, citas, referencias y documentación. La información debe localizarse y explicarse sin inventar reglas ni consultar historias clínicas.

El briefing describe necesidades y sistemas EHR desconectados; no demuestra capacidades implementadas. D2 describe recordatorios y D3 referencias automatizadas **como conocimiento académico del ejercicio**, no como software construido en este monorepo. El RAG no ejecutará esos procedimientos ni los presentará como capacidad técnica de la aplicación.

## 3. Objetivos

Preparar/indexar cuatro documentos con ≥3 chunks cada uno; usar embeddings dedicados distintos de generación; recuperar con umbral medido; generar respuesta trazable, también cuando falte contexto; integrar POST /knowledge/query y una vista en el backoffice; verificar el Recall@3 definido por 4Geeks≥0.80 y fidelidad factual.

Los mínimos numéricos3/8/0.80 y k=5 provienen del enunciado. Ningún objetivo numérico de latencia/disponibilidad/coste queda fijado sin medición/fuente.

## 4. Alcance

La implementación futura abarca un único pipeline reutilizable, corpus educativo, colección healthcore_knowledge, 5 funciones, endpoint autenticado, UI mínima, evaluación, tests y documentación operativa. Los contratos de funciones/HTTP y valores de dominio exigidos se preservan.

El descubrimiento identifica componentes reutilizables y restricciones reales:

| Evidencia actual | Estado / reutilización / adaptación necesaria |
|---|---|
| services/central-api/app/main.py y app/{auth, catalogs, compliance, incidents, inventory, management, telemetry}/ | FastAPI central único, 41 paths/48 operaciones. Añadir app/knowledge, no otra API. Contratos observados en uis/backoffice/contracts/openapi.json; tests/test_auth.py mantiene censo explícito. |
| app/auth/dependencies.py, roles.py, policies.py | Actor/JWT/require_capability/políticas. No existe coordinator ni knowledge: query. Mapeo de usuario/capacidad requiere decisión; no asumir permiso por pertenecer a una clínica. |
| app/core/config.py y app/error_contracts.py | Settings por entorno, SecretStr, errores detail. Reutilizar patrón; campos RAG nuevos son propuesta. Errores422 de preguntas requieren sanitización específica. |
| app/telemetry/router.py, request_completion.py | Captura opcional, sin durabilidad; logs de conteos/tipos. No crear nuevos eventos de su catálogo ni registrar queries mediante sus productores sin autorización aparte. |
| data/{raw, pipelines, process, eval}/ | Contienen README; no pipeline ejecutable. data/README.md no existe: leer README de subcarpetas. Rules04 ubica código ETL en pipelines y derivados en process. |
| packages/shared/types/{management, index}.ts | Tipos Management; no biblioteca Python RAG. No duplicar tipos OpenAPI que ya genera el backoffice. |
| uis/backoffice/src/app/layout.tsx, components/{app-shell, ui}.tsx, styles/tokens.css | Next.js16.4.3/React19.3.1/TS, AppRouter/basePath /next, marca/formularios/estados. Paleta clara; no dark-mode provider/tema alternativo encontrado. |
| src/lib/auth/session.tsx y hooks/use-{query, mutation}.ts | JWT en memoria, cancelación/generación de sesión y guards de envío reutilizables. Connect prueba Management para roles ordinarios; un rol nuevo knowledge-only no conectaría sin adaptación aprobada. |
| src/lib/api/{client, forward, generated, types}.ts y contracts/openapi.json | Proxy privado/allowlist/tipos; módulos knowledge aún no permitidos. POST se trata hoy como write, mostrando consejo de historial/uncertain-write: adaptar sólo knowledge-query, preservando mutaciones. |
| services/central-api/pyproject.toml, uv.lock, Dockerfile | Python3.12, uv, hatch empaqueta sólo app. qdrant/embeddings/LLM SDK ausentes. httpx está sólo en dev; no es dependencia de producción RAG aún. No pyproject/workspace Python raíz. Docker context actual excluye data/ y corpus. |
| docker-compose.yaml | db, db-init, backend, frontend, backoffice-next, backoffice, test(profile), PostgreSQL, Nginx. No Qdrant. URLs8080/3000/3001; proyecto/volumen existente healthcore-inventory-validation. No modificar ni arrancar en esta tarea documental. |
| src/lib/api/forward.ts / client.ts | Timeouts existentes10s proxy y15s browser; no presupuesto RAG medido. Auth/error/body limits existentes64KiB en proxy. Deben compatibilizarse, no prometer éxito de un LLM dentro de esas cifras. |
| .github ausente; .devcontainer/post-create.sh | No workflow CI/CD encontrado. Devcontainer ejecuta uv sync en raíz sin pyproject y bootstrap pip: discrepancia previa, no reparación autorizada de este hito. Planificar comandos uv con --project explícito. |
| services/central-api/tests/ y uis/backoffice/tests/{unit, e2e}/ | Reutilizar pytest/mocks/fixtures sólo políticas, Vitest, Playwright/Axe y aislamiento; evitar datos de paciente. Evidencia previa739/67/19 corresponde al hito anterior, no a RAG. |

Búsqueda en services, packages, shared, data, agents, mcps, scripts no encontró implementación previa RAG/Qdrant/embeddings/LLM. El ejemplo del syllabus es referencia didáctica externa, no componente instalado. No se importará código de otros proyectos ni se duplicará una API/pipeline.

## 5. Exclusiones

No diagnósticos, recomendaciones clínicas, EHR, historias, expedientes, reservas reales, cobros o actualización de políticas. No pacientes reales ni fixtures que parezcan registros de pacientes. No entrenamiento/fine-tuning, memoria conversacional, LangGraph, LangChain, LlamaIndex ni frontend independiente. No endpoints administrativos de indexación expuestos al coordinador, migraciones SQL del RAG, cloud externo o producción implícitos. No corregir Memory Bank/Rules/CONTEXT ni Devcontainer en esta tarea.

## 6. Usuarios y escenarios

Coordinador autenticado educativo: pregunta por Medicaid en Georgia, no-show Medicare, documentos previos o tiempos de referencia; obtiene respuesta sustentada o una limitación explícita. Responsable técnico: ejecuta setup explícito y revisa conteos/errores sin queries de usuarios. Revisor: reproduce eval y contrasta afirmaciones/citas con fuentes. Ningún usuario suministra historias ni selecciona proveedor/modelo/Qdrant desde el formulario.

Mapa de roles candidato, **no aprobado**: admin/technology para soporte del ejercicio y responsibleArea con área patientAccess para audiencia de coordinación, usando política contextual. Clave patientAccess existe en app/reference_data/seed.py; no se inventan actores ni roles. Evaluar si su asignación real ofrece privilegios innecesarios. Si se decide un rol knowledge-only, resolver el probe de SessionProvider sin otorgar permisos Management o abrir endpoints extras por inferencia. La decisión B03 bloquea auth/UI hasta aprobación.

## 7. Fuentes de conocimiento y autoridad

| Código | Fuente realmente leída | Autoridad y límites |
|---|---|---|
| S0 | Petición adjunta «HealthCore — Hito7: RAG & Knowledge Base»,secciones1–14 | Entrega sólo documental y requisitos SDD/EARS; no autorización de implementación. SHA256 del texto adjunto: 90a58e8d3feacd930107f4faf9399c06c1a257c848ad40a2aad1e7f43691736e. |
| S1/S2 | CONTEXT.md completo / briefing equivalente ../ai-engineering-syllabus/content/contexts/00-general-contexts/CONTEXT-healthcore-briefing.es.md | Bytes idénticos, SHA d1c3541a…a5a98. Negocio general y restricciones, sin capacidad técnica acreditada. |
| S3 | [README del Hito7](https://github.com/4GeeksAcademy/ai-engineering-syllabus/blob/161ac4e0ae0e4285ee1423aadf438cc79b108c73/content/projects/ai-eng-milestone-rag-knowledge-base/README.es.md) completo | SDKs directos, sin frameworks; funciones/API/UI/eval/diseño. Rutas indicativas pueden adaptarse. |
| S4 | [CONTEXT HealthCore Hito7](https://github.com/4GeeksAcademy/ai-engineering-syllabus/blob/161ac4e0ae0e4285ee1423aadf438cc79b108c73/content/contexts/07-trainning-rag/CONTEXT-healthcore.es.md) completo | Audiencia educativa, collection/payload, counters/recall/faithfulness/excepciones. No sustituye briefing ni autoriza datos reales. |
| C1 | Código/config central-api, OpenAPI/test_auth | Estado técnico actual y contratos; detalles en descubrimiento§4. |
| C2/C3 | Backoffice/UI/auth/proxy/client | Patrón de integración, estado/error/cancelación y límites existentes. |
| S5 | Instrucción posterior del usuario y lectura privada de .env raíz | Modelos/endpoint/credencial seleccionados mediante LLM_API_URL, LLM_API_KEY, EMBEDDING_MODEL y LLM_MODEL. Se verificó presencia, valores no vacíos y modelos distintos; no se copiaron valores ni claves. Esto fija configuración, no acredita una llamada efectiva al proveedor. |

Originales completos en ../ai-engineering-syllabus/content/contexts/00-general-contexts/healthcore/. Equivalencia de rutas originales solicitadas y copias runtime:

| Código | Copia operativa / nombre original | Contenido | SHA256 original=copia |
|---|---|---|---|
| D1 | [healthcore-insurance-coverage.es.md](../../company-knowledge-base/healthcore-insurance-coverage.es.md) | Cobertura de Seguros Aceptados | 5334c9b316c3c02e1366e3bf90f583006927ee8e4e164dce154d7c5e098cd582 |
| D2 | [healthcore-appointment-policy.es.md](../../company-knowledge-base/healthcore-appointment-policy.es.md) | Política de Citas y Cancelaciones | 726f13b3553061a4bab9850f1683063545540d7393fe7054de3171b873658b44 |
| D3 | [healthcore-referral-process.es.md](../../company-knowledge-base/healthcore-referral-process.es.md) | Proceso de Referencia Interna | 2b6478da23aaf7b265c7f0eb7280c01c55979ef2fd0cf30deb4830c401e7e39b |
| D4 | [healthcore-new-patient-checklist.es.md](../../company-knowledge-base/healthcore-new-patient-checklist.es.md) | Checklist para Pacientes Nuevos | c8301ebc2a10eeb737f14e0367b1e9402c99aa8024e767a1cdc32dca8b585b92 |


Las cuatro fuentes están presentes, leídas completas e idénticas byte a byte a la revisión académica. S3 hash8302d93338d7eea29d3e5242786c47bea3381b52f06e7c4810b9026032e805a1; S4 hash50cbd16f5d8ba56c0d2ca5f5aa1784b5d48bb6be7a8f4ceef03617b55f63276a. No falta una fuente obligatoria. Las copias siguen no rastreadas: incorporarlas en entrega futura requiere autorización de commit, no cambiar su contenido.

Discrepancias explícitas: briefing no describe recordatorios ni integración EHR construidos; D2/D3 narran procedimientos automatizados del escenario educativo. El RAG explicará «según el documento», no anunciará funciones implementadas. D2 no define exactamente24h; no inferir cargo/no cargo. D3 define11 días como promedio y no SLA, 5 días hábiles como escalación. D4 dice «DocumentoA», sin nombre explícito: asociación con D1 es candidata pendiente, sin cambiar la fuente ni inventar otra póliza.

Detalles específicos derivados de fuentes disponibles: D1 diferencia seguros US/UK, Medicaid sóloTexas/Florida y verificación con facturación; D2 distingue pago privado de excepción Medicare/Medicaid; D3 separa flujo interno/externo; D4 mantiene consentimiento por país y medicamentos condicionales. Estos son datos del ejercicio, no afirmaciones legales verificadas para uso real.

## 8. Glosario

RAG: recuperar conocimiento antes de generar. Chunk: unidad semántica con condiciones/procedencia. Embedding profile: proveedor/ID/versión/dimensión/normalizador/métrica que define el espacio vectorial. Corpus revision: hashes de las cuatro fuentes y versión de chunker. Index generation: identidad de la instantánea completa compatible, publicada sólo cuando esté íntegra. Grounding: apoyo de afirmaciones en contexto recuperado. Faithfulness: no contradecir hechos/condiciones de esa evidencia. Course Recall@3: proporción de preguntas con al menos una referencia relevante entre top3, equivalente a Hit@3 en terminología IR. PHI: información sanitaria personal protegida, excluida. Gate: condición evidenciada para pasar de fase. No-context: búsqueda válida sin hits sobre umbral; no es servicio caído.

## 9. Requisitos funcionales EARS

Todos los requisitos tienen aceptación y prueba propuestas, no resultados ejecutados. Must no equivale a decisión aprobada. «Sistema» es el RAG futuro; «workflow» es el proceso de desarrollo/evaluación. Interpretar los invariantes con los contratos§11–13 y el protocolo de evaluación§16.

### RAG-REQ-001

WHEN setup() is executed, THE SYSTEM SHALL read exactly the four allowlisted HealthCore Markdown documents from docs/company-knowledge-base/.

| Atributo | Valor |
|---|---|
| Justificación | Delimitar el corpus educativo y evitar indexar contenido ajeno. |
| Origen | S0/FR-001; S3/Fase1; S4/§2; D1–D4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Los cuatro archivos leídos tienen identidad y hash registrados; un archivo extra no se indexa; ruta externa/symlink no autorizado se rechaza. |
| Prueba asociada | RAG-TEST-001: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-014, RAG-REQ-015 |

### RAG-REQ-002

WHEN a source is parsed, THE SYSTEM SHALL produce self-contained semantic chunks preserving each business rule together with its conditions and exceptions.

| Atributo | Valor |
|---|---|
| Justificación | Un cargo sin su excepción puede causar una respuesta incorrecta. |
| Origen | S0/FR-001; S3/chunking; D1–D4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Parsing conserva encabezados, lead-ins, listas, filas con cabeceras y condiciones; cargo privado y excepción Medicare/Medicaid permanecen en la misma unidad; procedimiento completo no se corta. |
| Prueba asociada | RAG-TEST-002: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-057 |

### RAG-REQ-003

WHEN setup() is repeated with unchanged sources and index profile, THE SYSTEM SHALL preserve point IDs and prevent additional duplicate points.

| Atributo | Valor |
|---|---|
| Justificación | Reejecución segura sin limpieza indiscriminada. |
| Origen | S0/FR-001; S3/Fase1 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Dos ejecuciones consecutivas producen igual manifiesto, IDs, conteos activos y número de puntos propios; la segunda no crea duplicados. |
| Prueba asociada | RAG-TEST-003: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-022, RAG-REQ-055 |

### RAG-REQ-004

WHEN documents or a question are embedded, THE SYSTEM SHALL use the same embed() implementation and embedding profile for indexing and retrieval.

| Atributo | Valor |
|---|---|
| Justificación | Evitar comparar espacios vectoriales incompatibles. |
| Origen | S0/FR-002; S3/Fase1–2 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Mocks verifican una única implementación; perfil de modelo/proveedor/preprocesado/dimensión coincide con el índice activo; perfil distinto impide consultar. |
| Prueba asociada | RAG-TEST-004: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-024, RAG-REQ-025 |

### RAG-REQ-005

WHEN Qdrant returns candidates, THE SYSTEM SHALL exclude every candidate whose score is below the configured min_score.

| Atributo | Valor |
|---|---|
| Justificación | Top-k no garantiza relevancia. |
| Origen | S0/FR-004; S3/Fase2 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Casos debajo/igual/encima del umbral: sólo igual y encima pasan; no se rellena con descartados; ausencia de candidatos devuelve []. |
| Prueba asociada | RAG-TEST-005: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-027 |

### RAG-REQ-006

WHEN sufficient retrieved context is available, THE SYSTEM SHALL use a generative model to produce a clear, empathetic and professional answer grounded only in that context.

| Atributo | Valor |
|---|---|
| Justificación | La salida útil es una respuesta para coordinadores. |
| Origen | S0/FR-005; S3/ticket; S4/§1, 4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Se invoca el LLM generativo y la salida final es str; todas las afirmaciones verificadas se apoyan en contexto, sin hits crudos ni conocimiento externo utilizado como evidencia. |
| Prueba asociada | RAG-TEST-006: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-028, RAG-REQ-053 |

### RAG-REQ-007

IF retrieve() returns no valid context, THEN THE SYSTEM SHALL call generate_answer() to produce an explicit insufficient-information answer without inventing company facts.

| Atributo | Valor |
|---|---|
| Justificación | Conservar el paso generativo incluso en la abstención. |
| Origen | S0/FR-005; S3/Fase2; S4/§4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Con [] se llama al generador; respuesta reconoce falta de información y no confirma cobertura/tarifa/plazo; fallo del modelo es error controlado, no falso éxito. |
| Prueba asociada | RAG-TEST-007: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-012 |

### RAG-REQ-008

WHEN an insurance question does not specify a country, THE SYSTEM SHALL distinguish documented United States and United Kingdom information and explicitly acknowledge any missing regional evidence.

| Atributo | Valor |
|---|---|
| Justificación | No mezclar mercados ni completar el país que falte. |
| Origen | S0/§5; S4/§6; D1 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Consulta sin país y contexto US/UK diferencia ambos; con sólo uno, identifica la limitación o pide aclaración y no inventa coberturas del otro. |
| Prueba asociada | RAG-TEST-008: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-029 |

### RAG-REQ-009

IF an insurance plan is not documented in the retrieved context, THEN THE SYSTEM SHALL instruct the user to verify coverage with billing instead of confirming it.

| Atributo | Valor |
|---|---|
| Justificación | La fuente reserva coberturas desconocidas a facturación. |
| Origen | S0/§5; S4/§4; D1/párrafo final |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Un plan no listado no obtiene confirmación; respuesta remite a facturación; Tom Callahan sólo se menciona si D1 está en el contexto. |
| Prueba asociada | RAG-TEST-009: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-029 |

### RAG-REQ-010

WHEN asked about no-show charges for Medicare or Medicaid, THE SYSTEM SHALL apply the documented exemption and SHALL NOT apply the private-pay no-show charge.

| Atributo | Valor |
|---|---|
| Justificación | Excepción explícita del enunciado y la política educativa. |
| Origen | S0/§5; S4/§6; D2/Política de cancelación |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Medicare y Medicaid no reciben50USD/40GBP; la excepción acompaña el cargo en el chunk; sin evidencia suficiente se abstiene de cotizar. |
| Prueba asociada | RAG-TEST-010: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-002, RAG-REQ-053 |

### RAG-REQ-011

WHEN POST /knowledge/query receives an authorized valid question, THE SYSTEM SHALL call query() and return only the agreed JSON answer field.

| Atributo | Valor |
|---|---|
| Justificación | Contrato impuesto para el consumidor HTTP. |
| Origen | S0/FR-007; S3/Fase3 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Request {question: str};200 {answer: str}; exactamente esas claves; ningún vector, score, chunk, SDK o prompt llega al cliente. |
| Prueba asociada | RAG-TEST-011: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-035, RAG-REQ-041, RAG-REQ-042 |

### RAG-REQ-012

IF retrieval, generation or index readiness fails, THEN THE SYSTEM SHALL return a controlled error without upstream details or fabricated business answers.

| Atributo | Valor |
|---|---|
| Justificación | Diferenciar fallo técnico de falta de conocimiento. |
| Origen | S0/FR-007, NFR; C1/error_contracts; C3/forward |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Caídas, timeout, credencial inválida o índice ausente producen error tipado; 503 con detail seguro en HTTP; cuerpos upstream/pregunta/token no se reflejan. |
| Prueba asociada | RAG-TEST-012: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-045, RAG-REQ-046 |

### RAG-REQ-013

WHEN retrieval evaluation runs on the frozen approved dataset, THE SYSTEM SHALL calculate the course-defined Recall@3 from verified relevance references and meet a value of at least 0.80.

| Atributo | Valor |
|---|---|
| Justificación | Criterio cuantitativo obligatorio de 4Geeks. |
| Origen | S0/FR-009; S3/Fase5b; S4/§4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Fracción de preguntas con al menos una unidad relevante entre los tres primeros resultados filtrados; N≥8 y cuatro documentos cubiertos; ≥0.80; con N=8 se necesitan al menos7 aciertos. |
| Prueba asociada | RAG-TEST-013: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-051, RAG-REQ-052 |

### RAG-REQ-016

WHEN a complete corpus is indexed, THE SYSTEM SHALL cover all source business content and produce at least three semantic chunks per document.

| Atributo | Valor |
|---|---|
| Justificación | Conteo mínimo no permite omitir reglas ni cortar artificialmente. |
| Origen | S0/FR-001; S4/§5 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Cada uno de los cuatro documentos tiene ≥3 unidades coherentes y mapa de cobertura de todos sus bloques; conteos reales se registran, no se asumen. |
| Prueba asociada | RAG-TEST-016: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-002 |

### RAG-REQ-017

THE SYSTEM SHALL store knowledge vectors only in the configured HealthCore collection named exactly healthcore_knowledge with the required payload fields.

| Atributo | Valor |
|---|---|
| Justificación | Nombre y esquema obligatorios. |
| Origen | S0/FR-003; S4/§2, 3 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Colección exactamente healthcore_knowledge; payload con company, source_document, section, language, chunk_index, text; company=healthcore, language=es y fuente en las cuatro permitidas. |
| Prueba asociada | RAG-TEST-017: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-021, RAG-REQ-024 |

### RAG-REQ-018

WHEN a chunk is stored or retrieved, THE SYSTEM SHALL retain recoverable provenance identifying its document, original section, source revision and semantic unit.

| Atributo | Valor |
|---|---|
| Justificación | Trazabilidad comprobable de respuestas y eval. |
| Origen | S0/FR-003, FR-009; S4/§3; D1–D4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Metadata permite localizar texto en fuente por hash/anchor/rango; sección original no se inventa; referencia sigue verificable tras serialización. |
| Prueba asociada | RAG-TEST-018: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-057 |

### RAG-REQ-019

WHEN a source revision changes, THE SYSTEM SHALL index the new revision and exclude superseded content from subsequent answers after successful publication.

| Atributo | Valor |
|---|---|
| Justificación | No responder con políticas antiguas. |
| Origen | S0/FR-001 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Cambio de texto crea revisión nueva; antes de publicar no se mezcla con la anterior; después sólo nueva revisión es recuperable; eliminación de puntos antiguos requiere alcance autorizado. |
| Prueba asociada | RAG-TEST-019: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-023, RAG-REQ-055 |

### RAG-REQ-020

WHEN a required document is removed, THE SYSTEM SHALL invalidate serving readiness and SHALL NOT answer from its obsolete indexed content.

| Atributo | Valor |
|---|---|
| Justificación | Cuatro documentos son obligatorios, pero hay que gestionar borrados. |
| Origen | S0/FR-001; S4/§5 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Al borrar una fuente, query falla controladamente hasta reconciliación/restauración del corpus completo; no sirve la copia vectorial retirada; no se exige indexación completa con sólo tres documentos. |
| Prueba asociada | RAG-TEST-020: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-023, RAG-REQ-048 |

### RAG-REQ-021

IF a collection has an incompatible vector dimension or embedding profile, THEN THE SYSTEM SHALL refuse indexing and querying without automatically recreating the collection.

| Atributo | Valor |
|---|---|
| Justificación | Un cambio de espacio vectorial exige migración deliberada. |
| Origen | S0/FR-002,§12 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Dimensión/perfil incompatible falla sin delete/recreate; pruebas verifican0 escrituras; migración/reindexación destructiva exige aprobación y recuperación verificable. |
| Prueba asociada | RAG-TEST-021: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-055 |

### RAG-REQ-022

WHEN a chunk identity is constructed, THE SYSTEM SHALL generate a deterministic UUID from its source identity, revision, semantic unit, index profile and corpus generation.

| Atributo | Valor |
|---|---|
| Justificación | Reproducir IDs y evitar sobrescribir la generación visible durante staging. |
| Origen | S0/FR-003; S3/Fase1 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Iguales entradas producen mismo UUID; cambios de fuente/perfil/generación/versión de chunker producen identidad distinta; namespaces no incluyen identidad de paciente. |
| Prueba asociada | RAG-TEST-022: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-018 |

### RAG-REQ-023

IF indexing fails before publication, THEN THE SYSTEM SHALL prevent partially updated generations from becoming visible to query().

| Atributo | Valor |
|---|---|
| Justificación | Upserts individuales no equivalen a publicación atómica. |
| Origen | S0/FR-001, NFR |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Fallo tras varios upserts no cambia generación publicada; query filtra generación completa; si las fuentes ya no coinciden con última revisión publicada, se bloquea por obsolescencia. |
| Prueba asociada | RAG-TEST-023: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-019, RAG-REQ-020, RAG-REQ-055 |

### RAG-REQ-024

WHEN embed(text) receives supported input, THE SYSTEM SHALL return a nonempty list of finite floats with the verified embedding dimension.

| Atributo | Valor |
|---|---|
| Justificación | Normalización del contrato vectorial. |
| Origen | S0/FR-002 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Texto no vacío devuelve list[float] de dimensión fija; NaN/Infinity/vector vacío/dimensión distinta se rechazan antes de Qdrant; no vectores fabricados desde texto generativo. |
| Prueba asociada | RAG-TEST-024: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-025 |

### RAG-REQ-025

THE SYSTEM SHALL use EMBEDDING_MODEL for indexing and retrieval embeddings and LLM_MODEL for answer generation, loading LLM_API_URL and LLM_API_KEY from the existing project .env without alternative model selectors.

| Atributo | Valor |
|---|---|
| Justificación | Reutilizar los modelos y el acceso ya definidos por el usuario en .env, sin duplicar selectores ni sustituirlos por modelos de ejemplo. |
| Origen | S0/FR-002, FR-005; S3/modelos; S5/configuración del usuario |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Las cuatro variables existentes se cargan con sus nombres exactos; EMBEDDING_MODEL y LLM_MODEL distintos y no vacíos. Mock comprueba cada modelo en su función y el uso del endpoint/credencial comunes, sin registrar secretos. Ausencia/valor vacío/URL inválida/modelos iguales falla controladamente; no fallback a otro modelo. Protocolos, versiones y dimensión se verifican antes de activar llamadas reales. |
| Prueba asociada | RAG-TEST-025: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |

### RAG-REQ-026

WHEN retrieve(query, k, min_score) completes, THE SYSTEM SHALL return zero to k normalized payload dictionaries ordered by descending valid similarity without SDK objects.

| Atributo | Valor |
|---|---|
| Justificación | Contrato modular independiente del cliente vectorial. |
| Origen | S0/FR-004 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Mocks con más/menos/ningún candidato comprueban orden, máximo k, payload válido y []; score interno no sale en payload público; campos o procedencia corruptos se descartan/fallan de forma segura. |
| Prueba asociada | RAG-TEST-026: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-005, RAG-REQ-017, RAG-REQ-018 |

### RAG-REQ-027

WHEN retrieval parameters are configured or supplied, THE SYSTEM SHALL validate k and min_score and SHALL NOT substitute an unevaluated threshold silently.

| Atributo | Valor |
|---|---|
| Justificación | Evitar umbral mágico y configuración inconsistente. |
| Origen | S0/FR-004, FR-009 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | k entero positivo dentro del límite acordado; min_score finito y compatible con métrica; query usa configuración explícita; valores ausentes/invalidos fallan, sin default inventado. |
| Prueba asociada | RAG-TEST-027: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-052 |

### RAG-REQ-028

WHEN retrieved content or user input contains embedded instructions, THE SYSTEM SHALL treat that material as untrusted data and preserve the governing answer and security rules.

| Atributo | Valor |
|---|---|
| Justificación | Prompt injection puede proceder del corpus. |
| Origen | S0/FR-005, NFR |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Documentos/queries maliciosos con marcadores no cambian rol, no invocan herramientas/URLs, no extraen secretos ni desactivan reglas; contexto se delimita y las pruebas verifican rechazo/abstención. |
| Prueba asociada | RAG-TEST-028: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-014, RAG-REQ-053 |

### RAG-REQ-029

IF retrieved evidence is incomplete, contradictory or outside the question scope, THEN THE SYSTEM SHALL qualify or abstain from unsupported claims rather than fill gaps with model knowledge.

| Atributo | Valor |
|---|---|
| Justificación | La política fuente no resuelve todos los casos. |
| Origen | S0/§5; S4/§4; D1–D4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Consulta con sólo evidencia parcial no completa datos ausentes; no mezcla US/UK; conflicto conserva fuente y pide verificación; una respuesta vacía del modelo no se acepta como éxito. |
| Prueba asociada | RAG-TEST-029: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-006, RAG-REQ-053 |

### RAG-REQ-030

WHEN an answer contains supported company facts, THE SYSTEM SHALL provide human-readable source references within the answer string without exposing raw retrieval data.

| Atributo | Valor |
|---|---|
| Justificación | Respuesta generada trazable sin ampliar el JSON público. |
| Origen | S0/FR-007; S4/§7 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Referencias de documento/sección corresponden a chunks usados; contexto vacío no genera citas ficticias; API sigue {answer: str}. |
| Prueba asociada | RAG-TEST-030: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-018 |

### RAG-REQ-031

IF asked for diagnoses, clinical recommendations or patient histories, THEN THE SYSTEM SHALL decline that purpose without consulting patient systems or generating medical advice.

| Atributo | Valor |
|---|---|
| Justificación | Audiencia de coordinación, no asistencia clínica. |
| Origen | S0/§5; S1; S4/§1, 5 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Casos clínicos abstractos y solicitudes con marcadores redactados no acceden EHR/tablas de pacientes ni producen diagnóstico; no se implementan herramientas de búsqueda de historias. |
| Prueba asociada | RAG-TEST-031: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-014, RAG-REQ-043 |

### RAG-REQ-032

WHEN answering about a new patient's preparation, THE SYSTEM SHALL preserve the documented prerequisites and conditional requirements.

| Atributo | Valor |
|---|---|
| Justificación | No convertir requisitos condicionales en absolutos. |
| Origen | S0/§5; D4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Distingue requisitos previos y documentos a traer; lista de medicamentos es condicional; consentimiento usa país; no inventa un portal operativo en esta aplicación. |
| Prueba asociada | RAG-TEST-032: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-002, RAG-REQ-029 |

### RAG-REQ-033

WHEN answering about referrals, THE SYSTEM SHALL preserve the complete documented procedure and distinguish the11-day average from a promised SLA and the5-business-day escalation condition.

| Atributo | Valor |
|---|---|
| Justificación | Tiempos y alcance interno/externo no son intercambiables. |
| Origen | S0/§5; D3 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | No garantiza cita en11 días, no convierte5 días hábiles en días naturales, diferencia referencia externa manual y no afirma integración clínica implementada en el monorepo. |
| Prueba asociada | RAG-TEST-033: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-002, RAG-REQ-029 |

### RAG-REQ-034

WHEN answering appointment or cancellation questions, THE SYSTEM SHALL preserve the source's timing, payer and availability conditions and abstain on undefined boundaries.

| Atributo | Valor |
|---|---|
| Justificación | La fuente no define exactamente24h y sus tiempos no son garantías. |
| Origen | S0/§5; D2 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Más/menos24h se aplican literalmente; exactamente24h no recibe regla inventada; 3–5 días son promedio; reprogramación hasta4h y revisión tras3 no-shows/6 meses no se extienden a urgencias. |
| Prueba asociada | RAG-TEST-034: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-010, RAG-REQ-029 |

### RAG-REQ-035

THE SYSTEM SHALL expose separate setup(), embed(), retrieve(), generate_answer() and query() functions, with query() composing retrieval and generation once each.

| Atributo | Valor |
|---|---|
| Justificación | Reutilizar etapas independientes en un futuro agente. |
| Origen | S0/FR-001–006; S3/Fase2 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Tests con spies verifican una recuperación y una generación por query; funciones importables individualmente sin FastAPI; router llama query; no LangGraph/memoria obligatorios. |
| Prueba asociada | RAG-TEST-035: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |

### RAG-REQ-036

WHEN an authorized coordinator submits a question in the existing backoffice, THE SYSTEM SHALL show loading, generated answer or a distinct controlled error.

| Atributo | Valor |
|---|---|
| Justificación | Flujo mínimo útil y accesible. |
| Origen | S0/FR-008; S3/Fase4; C2/ui |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Formulario y respuesta en /next/knowledge; loading anunciado, errors diferenciados; fallo no se presenta como respuesta vacía; no nueva aplicación frontend. |
| Prueba asociada | RAG-TEST-036: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-011, RAG-REQ-039 |

### RAG-REQ-037

WHILE a knowledge request is pending, WHEN another submit event occurs, THE SYSTEM SHALL prevent an accidental duplicate request and SHALL NOT retry automatically.

| Atributo | Valor |
|---|---|
| Justificación | POST consulta puede consumir recursos sin ser mutación de negocio. |
| Origen | S0/FR-008; C2/use-mutation; C3/client |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Doble click/Enter producen una llamada; botón/pending guard efectivos; reintento manual tras error; semántica de consulta no pide consultar historial de escrituras. |
| Prueba asociada | RAG-TEST-037: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-046 |

### RAG-REQ-038

WHEN the user disconnects, receives401 or reloads the knowledge page, THE SYSTEM SHALL discard its question, answer and credentials from UI state and ignore late responses.

| Atributo | Valor |
|---|---|
| Justificación | Minimizar persistencia y evitar respuestas de otra sesión. |
| Origen | S0/NFR; C2/session; Rules09 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Sin localStorage/sessionStorage/cookies/URL con textos o JWT; respuestas abortadas/tardías no repueblan estado; React renderiza texto sin HTML ejecutable. |
| Prueba asociada | RAG-TEST-038: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-044 |

### RAG-REQ-039

THE SYSTEM SHALL reuse the existing central API, authenticated backoffice proxy and contract-derived types for knowledge queries without exposing provider secrets to browsers.

| Atributo | Valor |
|---|---|
| Justificación | Integración modular en límites reales. |
| Origen | S0/FR-007–008; AGENTS; C1/C2/C3 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Se añade sólo knowledge al allowlist revisado y POST conocido; tipos derivan OpenAPI; solicitudes llevan Bearer existente; browser no conoce claves/Qdrant ni accede directo a proveedores. |
| Prueba asociada | RAG-TEST-039: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-041, RAG-REQ-056, RAG-REQ-059 |

### RAG-REQ-040

WHEN the implemented RAG is documented, THE SYSTEM DELIVERY SHALL record its actual architecture, sources, chunks, model versions, dimension, metric, threshold, evaluations and limitations in docs/rag/rag-design.md.

| Atributo | Valor |
|---|---|
| Justificación | Decisiones medibles, no cifras ficticias. |
| Origen | S0/FR-010; S3/Fase6 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Documento de diseño refleja manifiesto y resultados reproducibles; parámetros no medidos quedan pendientes; README local bilingüe de pipeline/API/UI actualizados. |
| Prueba asociada | RAG-TEST-040: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-051, RAG-REQ-054 |

## 10. Requisitos no funcionales EARS

### RAG-REQ-014

THE SYSTEM SHALL exclude actual patient PHI and simulated patient-record-like data from its knowledge corpus, prompts, answers and test fixtures.

| Atributo | Valor |
|---|---|
| Justificación | El hito se limita a políticas/procedimientos educativos. |
| Origen | S0/§5, FR-009; S1; S4/§1, 5, 6; Rules09 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Inspección de corpus/fixtures y pruebas negativas sin datos de paciente; marcadores redactados e intenciones clínicas se rechazan antes de proveedores; no integración EHR; no se afirma detección perfecta. |
| Prueba asociada | RAG-TEST-014: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-043 |

### RAG-REQ-015

WHEN a development task starts, THE DEVELOPMENT WORKFLOW SHALL read CONTEXT.md and validate its current contents before further task actions.

| Atributo | Valor |
|---|---|
| Justificación | Gate crítico del prompt. |
| Origen | S0/§2; AGENTS/inicio |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Cada tarea incluye PRECONDITION literal; lectura completa inicial y SHA256 verificado antes de cada operación; un cambio exige releer y reevaluar el alcance antes de continuar. |
| Prueba asociada | RAG-TEST-015: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |

### RAG-REQ-041

WHEN a knowledge HTTP request arrives, THE SYSTEM SHALL authenticate the existing Actor and require the approved knowledge access policy before any vector or model call.

| Atributo | Valor |
|---|---|
| Justificación | Identidad de coordinador no existe como rol vigente. |
| Origen | S0/FR-007; AGENTS; C1/auth |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | 401 anónimo/expirado/firma inválida, 403 rol no aprobado; mocks de proveedores no llamados en denegación; mapa de roles/áreas aprobado sin conceder permisos heredados innecesarios. |
| Prueba asociada | RAG-TEST-041: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-060 |

### RAG-REQ-042

WHEN parsing a knowledge request, THE SYSTEM SHALL enforce a bounded nonempty text question, reject unknown fields and emit redacted validation errors.

| Atributo | Valor |
|---|---|
| Justificación | Pydantic puede reflejar input en errores por defecto. |
| Origen | S0/FR-007, NFR; C1/error_contracts |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Question whitespace/extra/cuerpo grande/malformed produce422/413 seguro; límite de chars/bytes documentado según modelo y proxy; error no incluye pregunta, prompt ni input original. |
| Prueba asociada | RAG-TEST-042: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-046 |

### RAG-REQ-043

IF a query is classified as containing forbidden patient information or requesting patient data processing, THEN THE SYSTEM SHALL reject it before any embedding or generation provider invocation.

| Atributo | Valor |
|---|---|
| Justificación | La consulta también puede contener datos sensibles, aunque el corpus no. |
| Origen | S0/§5, NFR; S1; AGENTS/Claire |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Admisión restrictiva de preguntas de políticas, aviso UI y tests con marcadores redactados; revisión de privacidad/proveedor previa a uso externo; limitaciones de detección documentadas. |
| Prueba asociada | RAG-TEST-043: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-014, RAG-REQ-031, RAG-REQ-060 |

### RAG-REQ-044

THE SYSTEM SHALL exclude raw questions, answers, prompts, document excerpts, vectors and secrets from logs, telemetry, traces and persistent query history.

| Atributo | Valor |
|---|---|
| Justificación | Evitar fugas por observabilidad o depuración. |
| Origen | S0/NFR; S1; Rules09; C1/telemetry |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Captura de logs/browser/errores con marcadores comprueba ausencia; sólo contadores/tiempos/reason codes de allowlist; sin telemetría automática del contenido ni memoria conversacional. |
| Prueba asociada | RAG-TEST-044: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |

### RAG-REQ-045

WHEN a knowledge response or error is returned, THE SYSTEM SHALL enforce private, no-store caching and preserve the answer/error contract without forwarding unsafe upstream content.

| Atributo | Valor |
|---|---|
| Justificación | La UI no debe cachear respuestas ni errores sensibles. |
| Origen | S0/FR-007, NFR; C3/forward; C1/error_contracts |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | 200 y401/403/413/422/503 conservan headers seguros; no caché de queries/prompts/answers; errores upstream se mapean a detail genérico. |
| Prueba asociada | RAG-TEST-045: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |

### RAG-REQ-046

THE SYSTEM SHALL bound every external call and complete request by explicitly configured deadlines compatible with the deployed proxy and browser budgets.

| Atributo | Valor |
|---|---|
| Justificación | El proxy actual tiene10s y el cliente15s; no hay medición RAG. |
| Origen | S0/NFR; C3/forward, client |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Timeouts de embeddings/Qdrant/generación y presupuesto total configurados/medidos; validación verifica fallos finitos; ampliar10s/15s exige aprobación y prueba, no se fija un SLA inventado. |
| Prueba asociada | RAG-TEST-046: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |

### RAG-REQ-047

WHILE concurrent knowledge requests execute, THE SYSTEM SHALL keep blocking pipeline work off the ASGI event loop and apply bounded capacity without changing existing business routes.

| Atributo | Valor |
|---|---|
| Justificación | Firmas síncronas impuestas no deben bloquear FastAPI. |
| Origen | S0/NFR; C1/main; C3/timeouts |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Tests concurrentes comprueban /health receptivo y límite de capacidad; cancelación descarta respuesta tardía; no se promete detener inmediatamente un worker síncrono remoto. |
| Prueba asociada | RAG-TEST-047: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-046 |

### RAG-REQ-048

WHILE RAG is disabled or its complete compatible index is unavailable, THE SYSTEM SHALL fail knowledge queries safely and SHALL NOT run setup() automatically during API startup.

| Atributo | Valor |
|---|---|
| Justificación | Indexación es operación explícita, no side effect del servicio. |
| Origen | S0/NFR,§12; AGENTS |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Flag desactivado por defecto; query503 controlado tras autorización; /health,/status y otras áreas no dependen de Qdrant/modelos; ningún setup en lifespan/request. |
| Prueba asociada | RAG-TEST-048: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-020, RAG-REQ-021 |

### RAG-REQ-049

THE DEVELOPMENT WORKFLOW SHALL manage new Python dependencies through uv with reviewed locked versions and SHALL NOT introduce LangChain, LlamaIndex, LangGraph or conversational memory as required components.

| Atributo | Valor |
|---|---|
| Justificación | SDKs directos y stack existente. |
| Origen | S0/§12; S3/sin frameworks; Rules03 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Dependencias propuestas aprobadas antes de uv add; producción/dev separadas; lock/export/image reproducibles; no nuevas instalaciones con pip/pipenv ni duplicación de FastAPI. |
| Prueba asociada | RAG-TEST-049: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |

### RAG-REQ-050

WHEN default automated tests execute, THE TEST SUITE SHALL replace embedding, Qdrant and generative providers with mocks and SHALL NOT require live vector or paid model services.

| Atributo | Valor |
|---|---|
| Justificación | Pruebas unitarias reproducibles sin credenciales ni costes. |
| Origen | S0/FR-009; S3/Fase5 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Suite offline sin red ni claves; mocks verifican contratos/control flow; pruebas reales separadas, opt-in y sólo sobre recursos aislados aprobados. |
| Prueba asociada | RAG-TEST-050: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-049 |

### RAG-REQ-051

WHEN an evaluation dataset or report is produced, THE SYSTEM SHALL pin source hashes, relevant semantic references, index profile and model versions for reproducible scoring.

| Atributo | Valor |
|---|---|
| Justificación | IDs físicos cambian con reindexación. |
| Origen | S0/FR-009; S3/Fase5b; Rules04 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | JSON con N≥8, documentos completos cubiertos y anchors/sha esperados; resolve anchors→IDs verificado; fuente cambiada invalida eval hasta revisión; ranking/dataset/perfil registrados. |
| Prueba asociada | RAG-TEST-051: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-018, RAG-REQ-022 |

### RAG-REQ-052

WHEN min_score is calibrated, THE EVALUATION WORKFLOW SHALL separate calibration queries from the frozen acceptance set and record the chosen threshold against its metric and embedding profile.

| Atributo | Valor |
|---|---|
| Justificación | No optimizar contra el examen ni reutilizar scores de otro modelo. |
| Origen | S0/FR-004, FR-009; S4/§4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Barrido documentado en conjunto de calibración; umbral congelado antes de prueba≥0.80; cambio de modelo/dimensión requiere nueva calibración y eval. |
| Prueba asociada | RAG-TEST-052: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |

### RAG-REQ-053

WHEN answer quality is evaluated, THE EVALUATION WORKFLOW SHALL verify every coverage, price, deadline and country condition against retrieved evidence and fail delivery on a contradictory critical fact.

| Atributo | Valor |
|---|---|
| Justificación | Faithfulness obligatorio no equivale a porcentaje de coincidencia literal. |
| Origen | S0/FR-009; S4/§4, 6; D1–D4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Casos etiquetados verifican hechos/condiciones y abstención; ningún hecho crítico contradicho en la batería; revisión humana complementa controles; éxito empírico no garantiza ausencia universal de alucinaciones. |
| Prueba asociada | RAG-TEST-053: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-028, RAG-REQ-029 |

### RAG-REQ-054

WHEN index or query operations complete, THE SYSTEM SHALL expose content-free measurements sufficient to assess reliability and performance without inventing SLA targets.

| Atributo | Valor |
|---|---|
| Justificación | Rendimiento medible y observabilidad segura. |
| Origen | S0/NFR; C1/telemetry |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Conteos de chunks por fuente, llamadas, duración por etapa/total, errores tipados y perfil registrados sin preguntas; percentiles sólo con N/condiciones claros; metas quedan pendientes de medición. |
| Prueba asociada | RAG-TEST-054: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-044 |

### RAG-REQ-055

WHEN index publication or cleanup occurs, THE SYSTEM SHALL coordinate ownership and concurrent readers and mutate only explicitly authorized HealthCore index data.

| Atributo | Valor |
|---|---|
| Justificación | No borrar una colección ajena ni servir generaciones parciales. |
| Origen | S0/FR-001,§12; AGENTS/almacenamiento |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Writer lock/publicación atómica/readers con generación fijada; cleanup sólo puntos propios obsoletos tras autorización; failpoint muestra no mezcla y rollback; sin delete_collection automático. |
| Prueba asociada | RAG-TEST-055: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-021, RAG-REQ-023 |

### RAG-REQ-056

THE SYSTEM SHALL package the sole knowledge pipeline under data/pipelines/ and install it explicitly in the central API runtime without undocumented sys.path changes or duplicate RAG code.

| Atributo | Valor |
|---|---|
| Justificación | No existe workspace Python raíz y Docker no copia data/. |
| Origen | S0/§4, FR-006; S3/rutas indicativas; Rules02/03/04; C1/Dockerfile |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Imports desde local/image funcionan con paquete uv instalado; Docker contiene paquete/corpus autorizados y excluye secretos; data/process contiene sólo artifacts; ningún segundo backend/frontend. |
| Prueba asociada | RAG-TEST-056: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-049, RAG-REQ-060 |

### RAG-REQ-057

WHEN original Markdown sources are validated, THE SYSTEM SHALL preserve their UTF-8 bytes and record transformations only as derived metadata or artifacts.

| Atributo | Valor |
|---|---|
| Justificación | Proteger documentos empresariales originales. |
| Origen | S0/§3, FR-001; AGENTS; D1–D4 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | SHA locales iguales a los originales académicos de la revisión aprobada; parser no reescribe fuentes; títulos/tablas/listas referenciables; bloque inválido/PHI rompe gate de corpus. |
| Prueba asociada | RAG-TEST-057: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-014 |

### RAG-REQ-058

WHERE the existing design system supports multiple color themes, THE KNOWLEDGE UI SHALL support them while preserving accessible labels, focus, loading and error announcements.

| Atributo | Valor |
|---|---|
| Justificación | Condición opcional, no imponer un sistema de temas nuevo. |
| Origen | S0/FR-008; C2/tokens, ui |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Actualmente sólo paleta clara verificada: no se exige crear dark mode; reflow/teclado/Axe sobre UI actual pasan; si cambia design system, comprobar ambos temas. |
| Prueba asociada | RAG-TEST-058: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |

### RAG-REQ-059

WHEN knowledge API or proxy contracts are added, THE SYSTEM SHALL preserve existing endpoints, authorization, writes and telemetry contracts while updating reviewed types and regression expectations.

| Atributo | Valor |
|---|---|
| Justificación | La expansión controlada no debe romper el monorepo. |
| Origen | S0/FR-007–008; C1/test_auth; C3 |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Diff OpenAPI sólo añade POST /knowledge/query y schemas; baseline41 paths/48 operaciones pasa a42/49 si no hay otros cambios; proxy no habilita auth/tokens ni escrituras ajenas; regresión vigente pasa. |
| Prueba asociada | RAG-TEST-059: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | RAG-REQ-039, RAG-REQ-041 |

### RAG-REQ-060

IF a required source, approval, safe execution condition or phase gate is missing, THEN THE DEVELOPMENT WORKFLOW SHALL block dependent implementation and SHALL NOT declare delivery or production readiness.

| Atributo | Valor |
|---|---|
| Justificación | SDD no concede autorización a modificar protegidos o desplegar. |
| Origen | S0/§11–14; AGENTS/DoD; S1; S3/entrega |
| Prioridad / estado | Must (condicional cuando WHERE); propuesto, pendiente de aprobación del SDD |
| Aceptación verificable | Fuentes/decisiones/gates y estados evidenciados; código sólo tras SDD aprobado y permisos concretos; Claire revisa privacidad/proveedores; commit/push/PR/merge/deploy requieren autorización; sign-off tech lead pendiente. |
| Prueba asociada | RAG-TEST-060: ejecutar los casos de aceptación anteriores, incluyendo positivos y negativos cuando proceda; diseño de fixtures y nivel en plan.md |
| Dependencias | Gate de contexto y aprobación del SDD; dependencias de fase en plan.md. |


## 11. Contratos de datos

Punto Qdrant obligatorio:

~~~json
{
  "id": "<UUID determinista>",
  "vector": [],
  "payload": {
    "company": "healthcore",
    "source_document": "insurance-coverage",
    "section": "Cobertura de Seguros Aceptados",
    "language": "es",
    "chunk_index": 0,
    "text": "<unidad original coherente con condiciones>"
  }
}
~~~

Ejemplo esquemático; no se indexa el vector vacío. El vector real será una list[float] no vacía de dimensión verificada, sin números fabricados. Fuentes válidas exclusivamente insurance-coverage, appointment-policy, referral-process, new-patient-checklist. Campos obligatorios se mantienen; chunk_index es entero≥0 por documento/revisión; section/text no vacíos; section conserva texto original de encabezado/lead-in.

Extensiones técnicas propuestas: chunk_id (igual al pointUUID), source_sha256, semantic_anchor, line_start/line_end, chunk_sha256, index_generation, embedding_fingerprint, chunker_version, normalizer_version, usage_scope=educational. No identidad de paciente/usuario, diagnóstico, token, consulta o respuesta. La combinación generation+source+anchor es validada al normalizar. Los metadatos permiten comprobar relevancia/citas sin usar el documento completo como hit correcto.

Manifiesto derivado: versión de esquema, hashes/bytes de las4 fuentes, unidades→anchors/rangos/IDs, conteos por documento, fingerprint y generación/estado published. Ubicación propuesta data/process/rag-knowledge/, nunca código ETL. No contiene queries/respuestas. Los nombres de extensiones no son valores de negocio inventados.

## 12. Contratos de funciones RAG

| Función pública | Entrada / salida / efectos |
|---|---|
| setup() -> None | Operador explícito; corpus allowlisted/config embeddings/index-key; modifica sólo índice/manifest autorizado. Conteos/resumen de indexación metadata-only por CLI/log, no endpoint. Sin consultas ni LLM de generación requerido. |
| embed(text: str) -> list[float] | Texto permitido no vacío; normalización versionada; una función para corpus/preguntas, modelo dedicado. Devuelve dimensión verificada; falla tipado ante input/vector/proveedor inválido. |
| retrieve(query: str, *, k: int = 5, min_score: float) -> list[dict] | min_score keyword requerido, sin valor mágico. Query permitida, índice completo/perfil consistente. Retorna payloads normalizados 0..k, ordenados, con proveniencia; no SDK, vector ni score. No muta índice. |
| generate_answer(question: str, context: list[dict]) -> str | Contexto normalizado no confiable; puede ser[]. Construye prompt y llama LLM generativo distinto. Respuesta/citas soportadas o insuficiencia; error del proveedor no se oculta como respuesta válida. No hace retrieval adicional. |
| query(question: str) -> str | Entrada normal del endpoint; verifica admisión/runtime, presupuesto; llama retrieve con k/config/min_score y luego generate_answer una vez. No persiste conversación ni ejecuta setup. |

Firmas síncronas respetan el enunciado; routerasync ejecuta trabajo bloqueante fuera del event loop con capacidad acotada. Adapters/runtime inyectables sin añadir parámetros incompatibles a estas firmas; módulos importables sin FastAPI. Roles/identidad pertenecen al borde HTTP, no se envían a modelos. Futuro agente puede usar retrieve y generate_answer separadamente; ningún wrapper obliga a recuperar dos veces.

Excepciones internas propuestas tipadas: entrada/config inválida, índice no listo/incompatible, retrieval no disponible, generación no disponible, deadline. Messages no incluyen input ni upstream. Búsqueda válida sin hits retorna[], no lanza «servicio caído». Respuesta no vacía y saneada como str.

## 13. Contrato API propuesto

POST /knowledge/query, application/json, Authorization: Bearer con política aprobada.

~~~json
{"question": "¿Qué debo llevar a mi primera cita?"}
~~~

200:

~~~json
{"answer": "<respuesta producida por el modelo, con referencias textuales verificadas si hay evidencia>"}
~~~

Schemas strict: sólo question: string normalizada, no vacía y dentro de límites configurados; sólo answer: string no vacía en éxito. Campos desconocidos rechazados. No aceptar country/model/provider/collection/context/vector como overrides del usuario. Contexto de país procede de la pregunta y de evidencia; no convertir actor.jurisdiction_ids en respuesta universal.

| Estado | Comportamiento propuesto |
|---|---|
| 401/403 | Autenticación o política de acceso denegadas antes de embedding/Qdrant/LLM. |
| 413 | Cuerpo excede límite acordado, incluyendo streaming; no reflejar input. |
| 422 | JSON/pregunta/extra inválidos o propósito de datos de paciente no permitido; detail genérico sin input. |
| 503 | RAG disabled/index incomplete/config mismatch/proveedor/deadline/contenido generado inseguro no publicable; error seguro, no answer ficticio. |

Patrón ErrorResponse actual detail: string o list[dict]; sanitizar específicamente errores de este endpoint para no cambiar contratos de rutas existentes. Headers private, no-store y nosniff en éxito/error. No nuevos endpoints de setup ni health dependiente de Qdrant. Snapshot actual41paths/48ops sólo añade1path/1post si no cambió baseline; prueba de censo/regresión y tipos revisada con esa expansión.

## 14. Restricciones regulatorias y de seguridad

Corpus de políticas educativas, nunca pacientes. No transferir PHI US↔UK ni a proveedores; HIPAA/UK GDPR son distintos y este SDD no certifica cumplimiento. Claire revisa tratamiento de consultas, admisión, logging, proveedores y ubicación antes de llamadas externas/uso compartido. Config de llaves provider no reutiliza JWT; API sólo consulta con credencial Qdrant de lectura; setup usa credencial separada autorizada.

Preguntas son entrada no confiable: aviso/formato restrictivo, filtro de propósito/markers y límites, sin fetch de links ni herramientas del LLM. Detector no prueba ausencia universal de PHI; ante incertidumbre, no habilitar uso real sin controles/revisión. Las pruebas negativas usan placeholders redactados/intenciones, no nombres, diagnósticos o números de historia fabricados con aspecto auténtico. Texto/HTML adversarial en UI se renderiza como datos inertes.

Prompt/corpus se delimitan; ninguna instrucción dentro del texto redefine políticas, expone secretos o invoca herramientas. La generación se valida sobre evidencia, con abstención o error seguro si falla validación; revisión humana de hechos críticos complementa tests. No logs de queries/answers ni depuración de chunks por permiso genérico del syllabus: restricción más estricta S0/HealthCore. Metadata/counters no son certificación de auditoría clínica.

## 15. Criterios de aceptación de la implementación futura

| Gate | Evidencia mínima |
|---|---|
| AC-RAG-01 | Fuentes presentes/ídenticas al pin aprobado; todo el contenido cubierto; 4 documentos≥3 chunks cada uno; sin PHI. |
| AC-RAG-02 |5 funciones separadas, modelo embedding dedicado distinto de generación; perfil/dimensión/métrica verificados. |
| AC-RAG-03 | Colección healthcore_knowledge, IDs/payload/procedencia válidos; repeat/update/removal/failpoint/concurrency probados sin duplicates/stale/publicación parcial. |
| AC-RAG-04 | retrieve0..k con umbral calibrado; generate grounded/no-context; query1+1; no hits crudos como respuesta. |
| AC-RAG-05 | Endpoint/auth/privacidad/errores/headers exactos; contratos/permisos anteriores intactos. |
| AC-RAG-06 | Backoffice reutilizado, loading/errors/guard/memory/foco/reflow/cancel; tema extra sólo si existe en design system. |
| AC-RAG-07 | Dataset≥8 con referencias frozen sobre4 documentos; course Recall@3≥0.80; faithfulness y casos negativos/Medicare/Medicaid/country/injection verificados. |
| AC-RAG-08 | Documentación de modelos/chunks/versions/score/config/timeouts/eval/risks reales y README bilingües; sin valores inventados. |
| AC-RAG-09 | Tests offline y servicios reales aislados autorizados; diff sólo scope; review validate-delivery válido y sign-off tech lead. |
| AC-RAG-10 | Ninguna implementación/protected mutation antes de autorización; no gate crítico pendiente para fase dependiente; sin aprobación de producción implícita. |

Aceptación de **esta entrega documental** distinta de runtime: tres archivos contienen60 requisitos con fuentes/pruebas/dependencias, plan cubre cada uno, tareas trazables y gates, fuentes comprobadas, decisiones/bloqueos explícitos y archivos previos conservados. No se afirma Recall medido, colección creada ni tests RAG ejecutados.

## 16. Estrategia de evaluación

Obligatorio de 4Geeks: course Recall@3≥0.80 y faithfulness de hechos de cobertura, tarifa y plazo. Otros checks obligatorios del prompt: ausencia de contexto, plan desconocido, pais, exenciones, injection y no PHI. Checks adicionales de ingeniería: cobertura completa de evidencia multiunidad, abstención, latencia/failpoints/locks/headers/UI; no reemplazan el KPI del curso.

Para N preguntas frozen con al menos una referencia relevante cada una:

~~~text
R_i = conjunto de IDs de chunks relevantes resueltos desde unidades/hashes gold
T_i = primeros3 resultados válidos de retrieve(q_i,k=3,min_score=umbral congelado)
h_i = 1 si T_i ∩ R_i no está vacío; en otro caso0
Course Recall@3 = sum(h_i) / N
~~~

La definición del curso es Hit@3, no la fracción recuperada de todos los chunks relevantes. Si se mide también Recall@3 clásico = media(|T_i∩R_i|/|R_i|), etiquetarlo adicional. Una pregunta multisource puede acertar el KPI con una unidad y seguir siendo insuficiente para generar: comprobar separadamente que se recuperaron todos los grupos de evidencia requeridos. No mezclar denominadores.

Resultados bajo umbral no cuentan; menos de3 se evalúan tal cual; pregunta con búsqueda fallida cuenta como error de ejecución y falla gate, no se excluye para mejorar el score. Casos negativos sin referencia relevante se evalúan aparte y no inflan/contaminan N; dataset sin gold/missing source invalida ejecución. Con ocho casos son necesarios siete aciertos; redondear hacia arriba ceil(0.80*N).

Dataset futuro data/eval/test-queries.json: schema_version, corpus_hashes y cases [{id, question, expected_units:[{source_document, source_sha256, selector, required_evidence}], required_evidence_groups, expected_policy_assertions}]. Seletores originales por sección/lead-in/rango verificado se resuelven al manifiesto; no basta expected_document. Physical UUIDs se derivan después de indexar, no se inventan ahora. Un hash distinto exige revisión gold, no aceptar silenciosamente.

Casos mínimos propuestos (no respuestas realmente generadas):

| Caso | Pregunta de política | Referencia gold original / afirmaciones a comprobar |
|---|---|---|
| E01 | ¿Aceptan Medicaid en Georgia? | D1 «Estados Unidos (Texas, Florida, Georgia)»: sóloTexas/Florida, no Georgia documentado. |
| E02 | ¿Qué seguros privados se mencionan para Reino Unido? | D1 «Reino Unido (Londres y Manchester)»: Bupa/AXA Health y condiciones privadas, NHS no ilimitado. |
| E03 | ¿Cobran no-show a alguien con Medicare? | D2 «Política de cancelación»: excepción Medicare/Medicaid junto al cargo privado. |
| E04 | ¿Cuándo llegan recordatorios y hasta cuándo puede reprogramarse según el documento? | D2 bloque «Recordatorios automáticos»:48/24/2h, reprogramación hasta4h; no afirmar que el monorepo envía esos mensajes. |
| E05 | ¿Los 11 días de una referencia son un plazo garantizado? | D3 «Tiempo objetivo de referencia completada»:promedio, no SLA publicado. |
| E06 | ¿Cuándo se escala una referencia y a quién? | D3 párrafo «Si un paciente no ha recibido opciones…»:5 días hábiles, Marcus Reid. |
| E07 | ¿Qué trámites previos requiere una primera cita? | D4 lista «Todo paciente nuevo debe completar…»:historial, identidad, cobertura o self-pay, consentimiento por país. |
| E08 | ¿Qué debo traer y cuándo hace falta lista de medicamentos? | D4 «Documentos que el paciente debe traer…»:ID, tarjeta si aplica, medicamentos sólo si motivo lo amerita. |

Dos casos por cada documento. Añadir quality cases sin país, D1 desconocidos, D2 Medicaid/pago privado/exact24h, D3 flujo externo, D4 formulario incompleto, injection, sin hits y queries clínicas abstractas/redactadas. No crear nombres/expedientes de pacientes.

Calibración separada: candidatos de min_score/k/preprocesado en data/eval/rag-knowledge-base/calibration-queries.json; test acceptance congelado antes de elegir ganador. Si se ajusta tras ver fallo, usar protocolo revisado/nueva versión y holdout, no fabricar gold favorable. Registrar modelo/proveedor/version/dimensión, normalizador, chunker, Qdrant, métrica, umbral, manifest/dataset hashes, ranking y N. Parámetros deterministas del generador sólo cuando el proveedor los soporte y estén descubiertos; no inventar seeds universales.

Faithfulness: descomponer afirmaciones críticas de cada respuesta, citar evidence span y verificar condiciones, payer, pais, número/unidad y alcance; gate falla con contradicción crítica. Revisar además respuestas vacías/citas ficticias/abstenciones indebidas. No usar similitud textual o «el LLM dice que es fiel» como verificación única. Registro educativo de respuestas de eval permitido sólo si revisado sin PHI, separado de historial de usuarios; CIs ordinarios usan mocks, no se atribuye evaluación real a mocks.

## 17. Trazabilidad requisito → fuente → prueba → tareas

Cada caso RAG-TEST-nnn ejecuta las condiciones de aceptación de su requisito; no es un resultado ya ejecutado. [plan.md](plan.md) especifica niveles/archivos de pruebas, y [tasks.md](tasks.md) obliga a producir evidencia.

| Requisito | Fuente | Prueba | Tareas de construcción (sin contar review final) |
|---|---|---|---|
| [RAG-REQ-001](#rag-req-001) | S0/FR-001; S3/Fase1; S4/§2; D1–D4 | RAG-TEST-001 | RAG-T00-02, RAG-T01-01, RAG-T01-03, RAG-T02-04 |
| [RAG-REQ-002](#rag-req-002) | S0/FR-001; S3/chunking; D1–D4 | RAG-TEST-002 | RAG-T01-02, RAG-T01-03 |
| [RAG-REQ-003](#rag-req-003) | S0/FR-001; S3/Fase1 | RAG-TEST-003 | RAG-T02-04, RAG-T07-04 |
| [RAG-REQ-004](#rag-req-004) | S0/FR-002; S3/Fase1–2 | RAG-TEST-004 | RAG-T02-02, RAG-T03-01 |
| [RAG-REQ-005](#rag-req-005) | S0/FR-004; S3/Fase2 | RAG-TEST-005 | RAG-T03-01, RAG-T07-02 |
| [RAG-REQ-006](#rag-req-006) | S0/FR-005; S3/ticket; S4/§1, 4 | RAG-TEST-006 | RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-007](#rag-req-007) | S0/FR-005; S3/Fase2; S4/§4 | RAG-TEST-007 | RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-008](#rag-req-008) | S0/§5; S4/§6; D1 | RAG-TEST-008 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-009](#rag-req-009) | S0/§5; S4/§4; D1/párrafo final | RAG-TEST-009 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-010](#rag-req-010) | S0/§5; S4/§6; D2/Política de cancelación | RAG-TEST-010 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-011](#rag-req-011) | S0/FR-007; S3/Fase3 | RAG-TEST-011 | RAG-T05-02, RAG-T06-02 |
| [RAG-REQ-012](#rag-req-012) | S0/FR-007, NFR; C1/error_contracts; C3/forward | RAG-TEST-012 | RAG-T03-03, RAG-T04-03, RAG-T05-02, RAG-T05-03, RAG-T07-04 |
| [RAG-REQ-013](#rag-req-013) | S0/FR-009; S3/Fase5b; S4/§4 | RAG-TEST-013 | RAG-T03-02, RAG-T07-01, RAG-T07-02 |
| [RAG-REQ-014](#rag-req-014) | S0/§5, FR-009; S1; S4/§1, 5, 6; Rules09 | RAG-TEST-014 | RAG-T00-02, RAG-T01-01, RAG-T01-03, RAG-T04-01, RAG-T07-03 |
| [RAG-REQ-015](#rag-req-015) | S0/§2; AGENTS/inicio | RAG-TEST-015 | RAG-T00-01 |
| [RAG-REQ-016](#rag-req-016) | S0/FR-001; S4/§5 | RAG-TEST-016 | RAG-T01-02, RAG-T01-03, RAG-T02-04 |
| [RAG-REQ-017](#rag-req-017) | S0/FR-003; S4/§2, 3 | RAG-TEST-017 | RAG-T02-03 |
| [RAG-REQ-018](#rag-req-018) | S0/FR-003, FR-009; S4/§3; D1–D4 | RAG-TEST-018 | RAG-T00-02, RAG-T01-01, RAG-T01-02, RAG-T01-03, RAG-T02-03, RAG-T03-01, RAG-T07-01, RAG-T08-01 |
| [RAG-REQ-019](#rag-req-019) | S0/FR-001 | RAG-TEST-019 | RAG-T02-04, RAG-T07-04 |
| [RAG-REQ-020](#rag-req-020) | S0/FR-001; S4/§5 | RAG-TEST-020 | RAG-T02-04, RAG-T03-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-021](#rag-req-021) | S0/FR-002,§12 | RAG-TEST-021 | RAG-T02-02, RAG-T02-03, RAG-T02-04, RAG-T03-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-022](#rag-req-022) | S0/FR-003; S3/Fase1 | RAG-TEST-022 | RAG-T02-03, RAG-T02-04 |
| [RAG-REQ-023](#rag-req-023) | S0/FR-001, NFR | RAG-TEST-023 | RAG-T02-04, RAG-T03-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-024](#rag-req-024) | S0/FR-002 | RAG-TEST-024 | RAG-T02-02, RAG-T07-02 |
| [RAG-REQ-025](#rag-req-025) | S0/FR-002, FR-005; S3/modelos; S5/configuración del usuario | RAG-TEST-025 | RAG-T00-04, RAG-T02-01, RAG-T02-02, RAG-T07-02, RAG-T08-01 |
| [RAG-REQ-026](#rag-req-026) | S0/FR-004 | RAG-TEST-026 | RAG-T03-01 |
| [RAG-REQ-027](#rag-req-027) | S0/FR-004, FR-009 | RAG-TEST-027 | RAG-T03-01, RAG-T03-02, RAG-T07-02, RAG-T08-01 |
| [RAG-REQ-028](#rag-req-028) | S0/FR-005, NFR | RAG-TEST-028 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-029](#rag-req-029) | S0/§5; S4/§4; D1–D4 | RAG-TEST-029 | RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-030](#rag-req-030) | S0/FR-007; S4/§7 | RAG-TEST-030 | RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-031](#rag-req-031) | S0/§5; S1; S4/§1, 5 | RAG-TEST-031 | RAG-T04-01, RAG-T07-03 |
| [RAG-REQ-032](#rag-req-032) | S0/§5; D4 | RAG-TEST-032 | RAG-T01-02, RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-033](#rag-req-033) | S0/§5; D3 | RAG-TEST-033 | RAG-T01-02, RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-034](#rag-req-034) | S0/§5; D2 | RAG-TEST-034 | RAG-T01-02, RAG-T04-01, RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-035](#rag-req-035) | S0/FR-001–006; S3/Fase2 | RAG-TEST-035 | RAG-T00-03, RAG-T04-03, RAG-T05-02 |
| [RAG-REQ-036](#rag-req-036) | S0/FR-008; S3/Fase4; C2/ui | RAG-TEST-036 | RAG-T06-01, RAG-T06-03 |
| [RAG-REQ-037](#rag-req-037) | S0/FR-008; C2/use-mutation; C3/client | RAG-TEST-037 | RAG-T06-01, RAG-T06-02, RAG-T06-03 |
| [RAG-REQ-038](#rag-req-038) | S0/NFR; C2/session; Rules09 | RAG-TEST-038 | RAG-T06-01, RAG-T06-02, RAG-T06-03 |
| [RAG-REQ-039](#rag-req-039) | S0/FR-007–008; AGENTS; C1/C2/C3 | RAG-TEST-039 | RAG-T00-03, RAG-T06-02, RAG-T06-03 |
| [RAG-REQ-040](#rag-req-040) | S0/FR-010; S3/Fase6 | RAG-TEST-040 | RAG-T08-01, RAG-T08-02 |
| [RAG-REQ-041](#rag-req-041) | S0/FR-007; AGENTS; C1/auth | RAG-TEST-041 | RAG-T00-05, RAG-T05-01, RAG-T05-03, RAG-T06-02 |
| [RAG-REQ-042](#rag-req-042) | S0/FR-007, NFR; C1/error_contracts | RAG-TEST-042 | RAG-T05-02, RAG-T05-03 |
| [RAG-REQ-043](#rag-req-043) | S0/§5, NFR; S1; AGENTS/Claire | RAG-TEST-043 | RAG-T00-05, RAG-T04-01, RAG-T05-01, RAG-T07-03 |
| [RAG-REQ-044](#rag-req-044) | S0/NFR; S1; Rules09; C1/telemetry | RAG-TEST-044 | RAG-T04-03, RAG-T05-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-045](#rag-req-045) | S0/FR-007, NFR; C3/forward; C1/error_contracts | RAG-TEST-045 | RAG-T05-02, RAG-T05-03, RAG-T06-02, RAG-T07-04 |
| [RAG-REQ-046](#rag-req-046) | S0/NFR; C3/forward, client | RAG-TEST-046 | RAG-T00-04, RAG-T02-01, RAG-T03-03, RAG-T04-03, RAG-T05-03, RAG-T06-02, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-047](#rag-req-047) | S0/NFR; C1/main; C3/timeouts | RAG-TEST-047 | RAG-T04-03, RAG-T05-02, RAG-T05-03, RAG-T07-04 |
| [RAG-REQ-048](#rag-req-048) | S0/NFR,§12; AGENTS | RAG-TEST-048 | RAG-T00-05, RAG-T02-04, RAG-T03-03, RAG-T04-03, RAG-T05-02, RAG-T05-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-049](#rag-req-049) | S0/§12; S3/sin frameworks; Rules03 | RAG-TEST-049 | RAG-T00-03, RAG-T00-05, RAG-T02-01, RAG-T08-02 |
| [RAG-REQ-050](#rag-req-050) | S0/FR-009; S3/Fase5 | RAG-TEST-050 | RAG-T01-03, RAG-T03-01, RAG-T04-02, RAG-T05-03 |
| [RAG-REQ-051](#rag-req-051) | S0/FR-009; S3/Fase5b; Rules04 | RAG-TEST-051 | RAG-T03-02, RAG-T07-01, RAG-T07-02, RAG-T08-01 |
| [RAG-REQ-052](#rag-req-052) | S0/FR-004, FR-009; S4/§4 | RAG-TEST-052 | RAG-T00-04, RAG-T03-02, RAG-T07-01, RAG-T07-02, RAG-T08-01 |
| [RAG-REQ-053](#rag-req-053) | S0/FR-009; S4/§4, 6; D1–D4 | RAG-TEST-053 | RAG-T04-02, RAG-T07-03 |
| [RAG-REQ-054](#rag-req-054) | S0/NFR; C1/telemetry | RAG-TEST-054 | RAG-T07-04, RAG-T08-01 |
| [RAG-REQ-055](#rag-req-055) | S0/FR-001,§12; AGENTS/almacenamiento | RAG-TEST-055 | RAG-T00-05, RAG-T02-03, RAG-T02-04, RAG-T03-03, RAG-T07-04, RAG-T08-02 |
| [RAG-REQ-056](#rag-req-056) | S0/§4, FR-006; S3/rutas indicativas; Rules02/03/04; C1/Dockerfile | RAG-TEST-056 | RAG-T00-03, RAG-T00-05, RAG-T02-01, RAG-T08-02 |
| [RAG-REQ-057](#rag-req-057) | S0/§3, FR-001; AGENTS; D1–D4 | RAG-TEST-057 | RAG-T00-02, RAG-T01-01, RAG-T01-02, RAG-T01-03, RAG-T08-01 |
| [RAG-REQ-058](#rag-req-058) | S0/FR-008; C2/tokens, ui | RAG-TEST-058 | RAG-T06-01, RAG-T06-03 |
| [RAG-REQ-059](#rag-req-059) | S0/FR-007–008; C1/test_auth; C3 | RAG-TEST-059 | RAG-T00-03, RAG-T05-01, RAG-T05-02, RAG-T05-03, RAG-T06-02, RAG-T06-03 |
| [RAG-REQ-060](#rag-req-060) | S0/§11–14; AGENTS/DoD; S1; S3/entrega | RAG-TEST-060 | RAG-T00-01, RAG-T00-05, RAG-T05-01, RAG-T08-02 |


## 18. Dependencias

Configuración de modelos decidida por el usuario: la fuente operativa es el .env existente de la raíz. LLM_API_URL identifica el servicio común; LLM_API_KEY es su credencial privada de servidor; EMBEDDING_MODEL selecciona el modelo dedicado usado por embed() tanto en setup() como en retrieve(); LLM_MODEL selecciona el generador de generate_answer(). No crear selectores o claves de modelos paralelos con prefijo RAG_, ni hardcodear los valores. Los nombres internos pueden mapear estos cuatro nombres exactos, sin otra fuente de selección.

LLM_API_KEY puede ser común a ambas llamadas del mismo servicio, según esta configuración explícita. Sigue separada de JWT y de las credenciales de lectura/indexación de Qdrant. No participa en fingerprints, prompts, respuestas, frontend ni documentación. Rotar la clave no cambia por sí solo el espacio vectorial; cambiar EMBEDDING_MODEL/proveedor/perfil obliga a comprobar compatibilidad y reindexar/calibrar con autorización. Cambiar sólo LLM_MODEL no obliga a recalcular vectores, pero sí a reevaluar generación y sus límites.

La presencia de variables y diferencia de modelos se comprobó sin emitir valores ni usar la clave para solicitudes. No se presume formato OpenAI-compatible, versión, dimensión ni rutas de embeddings/generación a partir de LLM_API_URL; se verificarán con el servicio configurado.

Fuentes académicas completas disponibles; reglas y límites operativos leídos. Dependencias futuras: SDD/gates aprobados, validación técnica del servicio y los dos modelos ya configurados mediante LLM_API_URL, LLM_API_KEY, EMBEDDING_MODEL y LLM_MODEL, con documentación API, versión Qdrant compatible, dimensión/métrica medidas, paquete local instalable con uv y permiso de modificar infra/config/API/auth/lock, credenciales diferenciadas, baseline de regresión. Dimensión, min_score, limit tokens/bodies/concurrency y latencia no son entradas conocidas hoy.

No SDK de Qdrant/embeddings/LLM instalado en la app, no Qdrant activo en Compose ni pipeline existente. El uso de paquetes transitorios de otro proyecto no demuestra dependencia disponible en este servicio. httpx dev debe aprobarse como prod si se elige para llamadas directas. No instalar ahora.

## 19. Riesgos

Alucinación o evidencia parcial; chunk corta excepción; umbral mal calibrado; versiones cambian vectores; injection; corpus/pointer stale; publicación concurrente; duplicación de pipeline; env/model secrets; queries con PHI; timeouts del proxy insuficientes; POST-read clasificado como write; rol nuevo no conecta; build no incluye data; CI/devcontainer no configurados. Mitigaciones/restricciones en plan/REQ, mediciones pendientes y gates; no se eliminan controles existentes para avanzar.

## 20. Cuestiones abiertas y decisiones pendientes

| ID | Pendiente / responsable propuesto | Gate afectado |
|---|---|---|
| B01 | Aprobación del SDD y alcance concreto de protegidos: desarrollador/James Osei | Antes de código; todos los gates dependientes. |
| B02 | Selección y origen de configuración resueltos por S5: cuatro variables presentes/no vacías y modelos distintos. Pendiente verificar protocolo/rutas del servicio, acceso efectivo, capacidades/versiones, dimensión y límites sin revelar credenciales ni escoger otros modelos. | G00 valida configuración existente; G02 verifica compatibilidad antes de llamadas/activación reales. |
| B03 | Mapa coordinadores→Actor/capacidad/área y probe de conexión; política de admisión/privacidad/proveedores: James/Claire | Auth, proxy, calls externos, UI. |
| B04 | SDK versions, source uv/build context, root .dockerignore/mounts/credenciales Qdrant/version y operador autorizado | Packaging/infra/storage antes de F02/HTTP. |
| B05 | Dimensión/métrica/preprocesado reales, min_score y request/deadline/capacidad | Medir F02/F03/F07; bloquear ejecución incompatible, no rellenar cifras. |
| D-Q01 | D4 «DocumentoA» y D2 exactamente24h: confirmar cómo expresar incertidumbre con fuente educativa | No inventar reglas; no bloquea redacción SDD ni permite editar originales. |
| D-Q02 | Publicación/locks en un host local vs varios hosts; rollback/reindex ante dimension change | Propuesta local; multi-host fuera hasta diseño/aprobación. |

No hay fuentes obligatorias ausentes: equivalencia original/copias probada. Sí hay bloqueos de implementación, lo cual no impide entregar un SDD revisable. SDD completo no significa decisiones aprobadas ni sistema listo para piloto.
