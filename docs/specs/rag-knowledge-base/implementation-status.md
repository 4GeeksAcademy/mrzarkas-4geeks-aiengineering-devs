# Hito 7 — Estado vigente y evidencia de validación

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


## Actualización vigente — corrección de telemetría autorizada

El usuario autorizó «aplica la solucion de telemetría». Se aplicaron exactamente
las dos líneas revisadas en test_telemetry_incident_producer.py: contador de
hechos de negocio excluye api_request_completed y auditId esperado usa keyring
regionalUS. Código de producción, auditoría y permisos sin modificaciones por
esta corrección. Diff revisado; cambios anteriores conservados.

127 tests de las suites de telemetría PASS. Regresión completa por configuración:
751PASS y8omitidos en entorno base; los8omitidos ejecutados en su DB/keyrings
sintéticos dedicados,8PASS. Cobertura total759tests distintos, sin tests pendientes
de ejecución en esta regresión. La ejecución única con todos los keyrings
conflictuó con el fixture que comprueba claves ausentes; se validaron ambas
configuraciones separadamente sin cambiar ese test ni la aplicación.

Evidencia: data/eval/rag-knowledge-base/telemetry-fix-validation.json.
El FAIL de telemetría registrado más abajo es histórico y queda resuelto.
validate-delivery de la corrección: PASS. Estado global del Hito7: BLOCKED,
por revisión humana de13respuestas G07,documentación final F08 y sign-off F09;
ninguno se declara concedido por esta autorización. No commits/push/PR/deploy.
La revisión vigente posterior a esta corrección está al final del archivo.


Fecha: 2026-11-28 (Europe/Madrid). Rama `feature/rag-knowledge-base`.
HEAD `09cc3ac3ef827b11c3e7d2255bae4a17a43c1af8`; sin staging ni commits.

F00–F06 validadas. F07 tiene mediciones técnicas satisfactorias, pero su gate
requiere revisión humana de hechos críticos: tasks RAG-T07-03, «controles y
revisión humana». F08/F09 permanecen pendientes según las dependencias del SDD.
El hito no está cerrado. La autorización HC-RAG-COMPLIANCE-001 es interna y
educativa; Claire es ficticia y no ha realizado revisión externa.

## Implementación disponible

- Paquete independiente `data/pipelines/knowledge`, con setup, embed, retrieve,
  generate_answer y query separados; 14 unidades semánticas completas.
- Qdrant local aislado 1.16.2 y `healthcore_knowledge` de 1024 dimensiones/Cosine.
  Indexación inicial 14 embeddings/9.4735 s; repeat 0 embeddings/0.0216 s;
  mismos IDs, sin duplicados. Clave de lectura rechaza escritura con 403.
- POST `/knowledge/query` permite admin, technology y responsibleArea únicamente
  de patientAccess; controles anteriores conservados y sólo una operación nueva.
- Backoffice `/next/knowledge`, texto inerte, estados de carga/error, sin historial
  persistente; cancelar/desconectar descarta respuestas y limpia la sesión.
- Composición 1 retrieve + 1 generación; límites de admisión, evidencias/payloads,
  publicación y lectores, fallo seguro y métricas sin contenido. El tiempo de
  recepción del cuerpo consume el presupuesto del endpoint.

## Evidencia técnica

| Validación | Resultado y evidencia |
|---|---|
| Pipeline offline | 64 PASS, pytest, `healthcore-rag-pipeline-tests.log` en /private/tmp. |
| API/auth/status final | 42 PASS en PostgreSQL recién creado; `healthcore-rag-final-api-tests.log`. |
| Suite API ampliada | 750 PASS / 8 SKIP con inventario aislado; las ocho exigen DB telemetry_validation. |
| Suites de telemetría dedicadas | 126 PASS / 1 FAIL con DB/keyrings sintéticos; siete de los ocho omitidos pasan. |
| Fallo preexistente | `tests/test_telemetry_incident_producer.py::test_real_postcommit_rollback_and_audit_links`, línea166: espera1 evento y observa5. Mismo fallo en copia temporal de main/auth del HEAD anterior, sin cambios RAG. No se modifica ese test en el checkout. |
| UI Node24 | types:check, typecheck, build y 73 tests PASS; `healthcore-rag-final-ui-tests.log` y build log. |
| Navegador | knowledge.spec.ts PASS, Chrome local con fixtures de presentación; teclado, Axe WCAG, 320/393/768/1350px, sin overflow ni almacenamiento y desconexión/reload. No representa el LLM real. |
| Recuperación real | retrieval-report.json: N8, courseRecall@3=1.00, classicRecall@3=1.00, grupos=1.00; umbral 0.42578167 fijado en split separado8+4. |
| Respuestas reales | answer-quality-report.json: 8 positivas+5 incertidumbres, todas responded; revisión técnica agente PASS, revisión humana pendiente. Evidencia inicial y diagnóstico conservados separadamente. |
| Endpoint con proveedor real | runtime-report.json: HTTP200,2.7251s; /health durante consulta200/0.0021s; compliance403;512 caracteres admitidos/HTTP200/2.181s; private,no-store. ASGI real con Qdrant y modelos reales, no navegador/HTTP de red completo. |
| Packaging | API y UI imágenes locales compiladas; sin despliegue ni secretos incorporados. |
| Preservación | change-audit.json:60 archivos protegidos/corpus/syllabus comprobados,0 cambios; .env original como prefijo exacto, cuatro variables iguales;0 coincidencias de claves reales en entrega,HEAD intacto,index vacío. |

La calibración no utiliza las ocho consultas de aceptación. No se fija seed o
sampling del proveedor sin soporte probado. Los tiempos son observaciones de
una batería secuencial local pequeña, no percentiles fiables, capacidad o SLA.
Input512 caracteres/2048bytes, body/respuesta proveedor65536bytes y generación
512tokens son límites locales, no máximos acreditados del gateway. Los máximos,
versiones de pesos, retención/subprocesadores y garantías siguen desconocidos.
No se envían pacientes ni PHI; el filtro no demuestra ausencia universal de PHI.

Los rechazos iniciales de N01/N03 fueron seguros. Se corrigió la aceptación de
una formulación explícita de límite no definido y el prompt para distinguir
US/UK/pedir país cuando las evidencias sólo cubren uno. No se alteró el gold,
umbral, corpus, modelos o claves. Segunda batería13/13 con resultados íntegros
para revisión humana, sin afirmar que validación de citas demuestra toda la
faithfulness de cualquier entrada futura.

## Contexto, diff y operaciones

Se consultó CONTEXT, AGENTS, Memory obligatorio, índices, arquitectura/conventions,
README y las nueve Rules por alwaysApply/globs. Código/config real prevalece
sobre afirmaciones históricas: uis/website sí existe. Hash CONTEXT antes de
operaciones: d1c3541a4cad712cabc447d725d965fc10394234d08440e29969141bf94a5a98.
El diff completo y los nuevos archivos se revisan además de git diff (que no
incluye no rastreados); inventario en change-audit.json. Contrato añade sólo
knowledge y dos schemas, sin cambiar ninguna ruta/schema anterior. Dependencias
nuevas fijadas por uv; versiones anteriores conservadas.

La imagen remota sufrió problemas TLS/EOF; se usó la imagen local1.16.2
verificada. No hace falta descarga manual mientras exista esa imagen local;
Compose pull_policy=never requiere importarla/obtenerla explícitamente en otro
host. Bundle159 CA ya confiadas por macOS, local e ignorado; nunca verify=false.
También se añadió en la VM local un archivo de CA públicas de DockerHub para
los intentos de descarga; no reemplazó truststore ni volúmenes existentes.
Qdrant permanece activo en el proyecto healthcore-rag-validation, puerto16333
loopback, red interna y volumen propio. El contenedor temporal de UI se detuvo;
los cinco contenedores anteriores y sus datos no se tocaron. No se acredita
coordinación flock entre kernels/hosts distintos: operador/API concurrentes
requieren mismo kernel y almacenamiento local; usar la CLI nativa con API nativa
para esa validación. No se declara rollout en contenedores concurrente probado.

## Pendientes y resultado

1. Revisar humanamente las13 respuestas de answer-quality-report.json según
   RAG-T07-03 antes de G07/F08; no sustituirlo por un PASS del agente.
2. Resolver el test antiguo de telemetría con alcance adicional autorizado.
   Corrección propuesta y probada sólo en copia temporal: filtrar eventos HTTP
   y calcular el auditId con el keyring regionalUS, sin cambiar producción.
3. F08: diseño docs/rag/rag-design.md y guía final bilingüe/config/reproducción.
4. F09: repetir validaciones necesarias, validate-delivery válido y sign-off
   humano tech lead. Commit/push/PR/deploy siguen expresamente sin autorizar.

RAG_ENABLED=false permanece en el .env. Los gates humanos no se inventan.
El informe final de validate-delivery de esta ejecución está al final de este
archivo; sustituye a las revisiones históricas del discovery.

## Anexo histórico — estados anteriores, no vigentes

# Hito 7 — Estado de ejecución y revisión de entrega

Fecha: 2026-11-28 (Europe/Madrid). Rama: `feature/rag-knowledge-base`.
HEAD: `09cc3ac3ef827b11c3e7d2255bae4a17a43c1af8`.

## Actualización vigente — HC-RAG-COMPLIANCE-001

### F02 — validación real completada

Qdrant local **1.16.2**, imagen ya disponible y verificada mediante `--version`,
fijada en Compose con `pull_policy: never`. Proyecto `healthcore-rag-validation`,
red interna propia y volumen nuevo `healthcore-rag-validation_rag-qdrant-data`.
Los contenedores y volúmenes anteriores se conservan.

Colección real `healthcore_knowledge`: dimensión **1024**, métrica **Cosine**,
14 puntos educativos. Primera indexación: 14 llamadas de embeddings,
9.4735 s; segunda: 0 llamadas, 0.0216 s, mismos IDs y generación, sin duplicados.
La clave de consulta devuelve **403 al intentar escribir** un punto propio sin
cambiarlo. Evidencia: `data/eval/rag-knowledge-base/index-validation.json`.

TLS resuelto con 159 CA públicas ya confiadas por macOS: 151 integradas,
siete entradas del sistema y una del usuario con confianza TrustRoot
predeterminada. Bundle local ignorado por Git en `infra/local-rag/ca.pem`;
SHA256 `5a21bb90e3a8b0d17db3f64a77b56418cb8d480654a4a00cbef5d5fea2c6c598`.
Python local y contenedor verificaron HTTPS/hostname con HTTP 200. No se
desactiva TLS ni se añaden certificados de pares sin confianza previa.
Las primeras exportaciones omitían las entradas nativas sin trustSettings,
que representan confianza predeterminada; esas pruebas fallaron y se corrigió
el parser antes de usar el bundle. Las cuatro variables/modelos originales
siguen idénticos; sólo se añadió configuración local de transporte.

35 pruebas offline PASS, incluyendo vectores inválidos, configuración,
idempotencia, publicación parcial, bloqueo de lectores, payload manipulado,
colección incompatible sin recreación y ownership de limpieza. Imagen actual
de la API construida con paquete local instalado, sin `.env` en imagen.
Las validaciones de modificación/remoción/failpoint se ejecutan sobre fixtures
y puntos propios; no se modifican los originales ni se borran colecciones.

G02 habilita F03 tras conservar toda esta evidencia. Umbral, generación RAG,
API, UI y evaluación de aceptación siguen pendientes de sus fases.

### F01 — corpus y chunking

RAG-T01-01/02/03 y G01: **PASS para el corpus educativo preparado**.
Paquete único en `data/pipelines/knowledge`, instalado como dependencia local
de central-api mediante uv 0.8.22. Parser markdown-it-py 4.0.0 y mdurl 0.1.2
fijados en el lock autoritativo de la API; ninguna versión previa modificada.
Scaffolding/instalación mínima adelantados desde T02-01 porque F01 necesita
el parser para sus pruebas; no se anticipa infraestructura/indexación/API/UI.
Dependencias y alcance ya autorizados por el desarrollador.

11 pruebas offline: **PASS, exit 0**, `11 passed in 0.14s`, comando
`services/central-api/.venv/bin/python -m pytest data/pipelines/knowledge/tests -q`.
Comprueban cuatro hashes, symlinks/faltas/extras/cambios/UTF-8, cobertura de
bytes y rangos completa, idempotencia de preparación, tablas/listas,
indivisibilidad de cargo/exención, cuatro pasos de referencia, promedio/no SLA,
requisitos condicionales y rechazo de unidades demasiado grandes sin truncar.
Fixtures adversariales sólo políticas/marcadores redactados en tmp_path.

Conteos reales: insurance-coverage=3, appointment-policy=4, referral-process=4,
new-patient-checklist=3; total 14. Derivados: `data/process/rag-knowledge/manifest.json`
y `chunks.jsonl`, estado `prepared_unindexed`. Originales sin modificaciones.
Modelo/perfil y límites se comprobarán con las unidades reales en F02.

`uv run --frozen` en sandbox falló en el launcher por panic de configuración
del sistema macOS antes de ejecutar pytest. Se usó directamente Python del
entorno instalado mediante uv; no se oculta el fallo ni se cambia de gestor.
F02 permanece dependiente de sus validaciones; el corpus no está indexado aún.

La [autorización del responsable del proyecto educativo](educational-scope-authorization.md)
resuelve el bloqueo histórico por revisión del personaje ficticio Claire.
No existe revisión externa ni certificación. Fuente adjunta SHA256:
`b030eb11fd4bcce4f5110312d16bb8242947a9d638b99d432c76d3d2215dde07`.
Esta actualización prevalece sobre el informe histórico inferior, que se
conserva como evidencia de la sesión anterior.

G00/RAG-T00-05: **PASS para avanzar a F01 educativa**, con alcance, corpus,
configuración, arquitectura, proveedor y modelos verificados. Ningún gate
de seguridad se elimina; pruebas runtime y fases posteriores siguen pendientes.

Proveedor: gateway `llm.4geeks.ai`, OpenAPI LiteLLM API 1.108.12. Rutas reales
confirmadas `/models`, `/embeddings`, `/chat/completions` y `/model/info`.
Ambos IDs exactos listados y accesibles HTTP 200. Un probe educativo por etapa:
embeddings 0.714 s, dimensión 1024, vector finito/no nulo, norma 4.491861;
generación 1.169 s, respuesta no vacía. `/models` 0.424 s. N=1 por etapa,
no benchmark/SLA/percentiles ni evaluación de faithfulness/Recall.
Los IDs completos figuran en la decisión; la clave nunca en evidencia.

`/model/info`: HTTP 200; embedding mode=embedding; generador
litellm_provider=openrouter. Límites max_tokens/max_input_tokens/
max_output_tokens/output_vector_size ausentes o null; upstream exacto de
embedding y residencia/retención/tratamiento no acreditados. Se documentan
como limitaciones del alcance educativo autorizado, jamás autorización de PHI.

TLS: httpx/certifi nativo falló por una CA no reconocida en su bundle. Se
consultó el servicio con `/usr/bin/curl` y su trust store del sistema,
manteniendo validación TLS activa, sin `-k`/verify=False. Clave suministrada
por stdin a curl, fuera de argumentos, archivos de evidencia y salidas.
El adaptador runtime requerirá configuración de confianza verificable en
F02; no se rebajan controles TLS para ocultar este hallazgo.

Comandos de discovery ejecutados (exit 0):
`services/central-api/.venv/bin/python /private/tmp/healthcore-rag-provider-probe.py`
y `services/central-api/.venv/bin/python /private/tmp/healthcore-rag-provider-metadata.py`.
Evidencia sanitizada temporal en `/private/tmp/healthcore-rag-provider-evidence.json`
y `/private/tmp/healthcore-rag-provider-metadata.json`. .env intacto, modelos
sin sustituciones, sin pacientes ni conversaciones persistentes.

uv no estaba en PATH. Se localizó uv 0.6.0 existente en caché y se ejecutó
uv 0.8.22 fijado, consistente con Dockerfile, mediante `uv --native-tls tool run
--from uv==0.8.22 uv --version`, con UV_CACHE_DIR temporal aislado. Exit 0.
No se interpreta instalación del gestor como dependencias del pipeline.

Documentos actualizados: spec, plan, tasks, esta evidencia y decisión nueva.
F01: RAG-T01-01/02/03 autorizadas para corpus/manifiesto/chunking/tests.
F02–F09 dependen de sus gates; no están completadas por estas llamadas.

## Alcance y autorización vigente

El desarrollador aprobó el SDD y autorizó la implementación por fases,
dependencias fijadas mediante uv, configuración local/Compose/.env, Qdrant
aislado, creación de `healthcore_knowledge`, indexación y limpieza sólo de
puntos propios obsoletos, API, contratos, permisos y UI existentes.
También autorizó pruebas y llamadas educativas al servicio configurado.
El mapa de acceso autorizado es admin, technology y responsibleArea de
patientAccess. No se conceden otros permisos.

Esta instrucción posterior sustituye las menciones históricas de «SDD
pendiente de aprobación» de los tres documentos. No acredita una revisión
de Cumplimiento ni autoriza commits, push, PR, despliegues, borrar colecciones
o volúmenes, cambiar originales, CONTEXT, Memory Bank o .agents.

## Ejecución F00

| Tarea | Resultado | Evidencia |
| --- | --- | --- |
| RAG-T00-01 | PASS | Contexto obligatorio leído en orden, índices, convenciones, Rules y README pertinentes; Git revisado; hash de CONTEXT verificado antes de las operaciones posteriores. |
| RAG-T00-02 | PASS | Cuatro documentos completos leídos y comparados byte a byte con originales locales del syllabus; hashes idénticos a spec §7; exactamente cuatro archivos, sin symlinks. Briefing y fuentes del Hito 7 consultados. |
| RAG-T00-03 | PASS para discovery | API central, auth, configuración, main, seed, contratos, proxy, cliente, sesión, dependencias, Docker y Compose inspeccionados; snapshot actual de 41 paths/48 operaciones; no ruta knowledge ni pipeline existente. |
| RAG-T00-04 | PARCIAL | Parser dotenv del entorno existente verifica las cuatro variables exactas, no vacías, modelos diferentes y URL HTTP(S) absoluta sin credenciales/query/fragment. Compatibilidad, rutas, dimensión y límites del proveedor no comprobados. |
| RAG-T00-05 / G00 | BLOCKED | Alcance, SDD y mapa de roles autorizados por el desarrollador. No se ha aportado evidencia de revisión de Claire sobre admisión/proveedores, exigida por tasks RAG-T00-05. Se solicitó su referencia al desarrollador. |

Hash de CONTEXT verificado:
`d1c3541a4cad712cabc447d725d965fc10394234d08440e29969141bf94a5a98`.
Baseline privado temporal: `/private/tmp/healthcore-rag-f00-baseline.json`,
622 archivos incluyendo los siete archivos no rastreados preexistentes y
comprobación de integridad de .env. No contiene valores de configuración.
El baseline se usa para detectar modificaciones, no como aprobación.

## Bloqueo y fases pendientes

[RAG-T00-05](tasks.md#rag-t00-05--aprobaciones-y-gates) exige
«obtener revisión Claire sobre admisión/proveedores» y declara
«F01 bloqueada si falta gate crítico». El punto de control F00 y
[plan §11](plan.md#11-gates-de-implementación-secuencial) prohíben avanzar
a fases dependientes con ese gate pendiente. No se interpreta la aprobación
del SDD como evidencia de una revisión de Cumplimiento inexistente.

F01–F08 quedan pendientes y F09 no puede cerrar el hito. No se han instalado
dependencias, implementado pipeline/API/UI, modificado permisos, iniciado
Qdrant, creado colecciones, indexado datos ni efectuado llamadas al proveedor.
Dimensión, métrica, umbral, budgets, Recall y faithfulness permanecen sin medir.
Los timeouts 10 s del proxy y 15 s del cliente son configuración observada,
no rendimiento acreditado del RAG. No se atribuyen tests históricos al hito.

Las fuentes educativas describen recordatorios y referencias automatizadas,
pero eso no demuestra capacidades construidas. Se mantienen las ambigüedades
de exactamente 24 h y «Documento A» sin modificar fuentes ni inventar reglas.

## validate-delivery — revisión de la ejecución disponible

Skill consultada explícitamente:
`.agents/skills/validate-delivery/SKILL.md`. No se afirma activación automática.
Se revisan discovery, alcance y evidencia; no se presenta este informe como
una entrega de implementación completada.

Archivos inspeccionados: CONTEXT, AGENTS, Memory obligatorio, índices y
conventions; nueve Rules; spec/plan/tasks y cuatro documentos del corpus;
fuentes originales locales del curso y briefing; README raíz, services,
central-api, data/raw/pipelines/process/eval, packages, backoffice, docs y
skills; diseño de restauración del monorepo; archivos de código/configuración
enumerados en RAG-T00-03; contenido completo de este informe y estado Git.

| Criterio | Estado | Método y evidencia |
| --- | --- | --- |
| AC-01 Contexto | PASS | Lecturas obligatorias y hash actual coincidente; contexto real contrastado con código. |
| AC-02 Negocio | PASS para lo realizado | Corpus educativo intacto; restricciones US/UK, ausencia de datos de pacientes y capacidades propuestas diferenciadas. |
| AC-03 Arquitectura | PASS para lo realizado | API central y backoffice existentes identificados; ningún árbol nuevo de aplicaciones. `/uis/website` sí existe actualmente, a diferencia del texto histórico de AGENTS/skill. |
| AC-04 Rules | PASS para lo realizado | Siempre activas y Rules por ámbito consultadas; no cambios a reglas; gates secuenciales respetados. |
| AC-05 Protegidos | PASS | Ningún protegido modificado; autorización de implementación registrada sin atribuir revisión Claire. |
| AC-06 Secretos/PHI | PASS para lo realizado | Configuración comprobada sin imprimir valores; corpus y nuevo informe revisados; no secretos ni registros de pacientes añadidos. |
| AC-07 Pruebas | BLOCKED para implementación | Checks de discovery PASS; suites pipeline/API/UI/evaluación no ejecutadas porque G00 no habilita las fases correspondientes. |
| AC-08 Aceptación | BLOCKED | G00 no cerrado; AC-RAG-01–09 aún no verificables como capacidades implementadas. |
| AC-09 Diff | PASS para lo realizado | Sólo este informe nuevo; siete archivos no rastreados preexistentes conservados; sin cambios staged/unstaged de archivos rastreados. |
| AC-10 Evidencia | PASS para discovery | Hashes, referencia Git, comprobaciones privadas y comandos registrados; métricas no medidas identificadas como pendientes. |

| Aceptación específica | Estado | Evidencia o pendiente |
| --- | --- | --- |
| AC-RAG-01 | BLOCKED | Fuentes 4/4 íntegras; chunking/cobertura/minimum de chunks pendientes de F01. |
| AC-RAG-02 | BLOCKED | Configuración de modelos validada; funciones y perfil/dimensión pendientes. |
| AC-RAG-03 | BLOCKED | Qdrant/indexación/idempotencia/concurrencia pendientes de F02. |
| AC-RAG-04 | BLOCKED | Retrieval, umbral y generación pendientes. |
| AC-RAG-05 | BLOCKED | Endpoint, permisos y contratos autorizados; implementación/pruebas pendientes. |
| AC-RAG-06 | BLOCKED | UI, proxy y validaciones de sesión/accesibilidad pendientes. |
| AC-RAG-07 | BLOCKED | Dataset frozen, calibración y evaluación real pendientes; no score atribuido a mocks. |
| AC-RAG-08 | BLOCKED | Diseño operativo y README de implementación requieren parámetros reales. |
| AC-RAG-09 | BLOCKED | Revisión disponible identifica bloqueo; suites y sign-off final pendientes. |
| AC-RAG-10 | PASS para lo realizado | No se avanza con gate crítico pendiente; no implementación o mutación anticipada ni aprobación implícita de producción. |

## Comprobaciones ejecutadas

- Python del entorno existente, con dotenv/hashlib/json/subprocess: PASS,
  exit 0. Verificó configuración privada, igualdad de los cuatro originales,
  snapshot OpenAPI y guardó baseline de integridad de 622 archivos.
- `shasum -a 256 CONTEXT.md`: PASS, exit 0, coincidente con spec.
- `git status --porcelain=v1 -uall`, `git branch --show-current`,
  `git rev-parse HEAD`, `git diff --stat`, `git diff --cached --stat`:
  PASS, exit 0; baseline de rama/HEAD y archivos preexistentes registrado.
- `git diff --check`: comprobación de whitespace de archivos rastreados;
  se complementa con revisión del archivo nuevo y comparación byte a byte
  contra el baseline privado, porque Git diff no incluye no rastreados.

NOT RUN: uv add/sync, build de imágenes, setup/embed/retrieve/generate/query,
Qdrant, suites RAG/API/UI y evaluación externa. No hay implementación
validada ni resultado Recall/faithfulness. No se modifica ninguna base de datos.

## Recomendación y estado final

Aportar referencia verificable de revisión de admisión/proveedores para este
alcance educativo, o decidir expresamente un cambio del gate para permitir
trabajo local educativo sin acreditar aprobación Claire. Las autorizaciones
de implementación, dependencias, permisos y configuración ya están dadas y
no necesitan repetirse. Una excepción al gate no certifica cumplimiento.
Después, resolver compatibilidad técnica de RAG-T00-04 y completar G00 antes
de F01; medir parámetros en sus fases, sin alterar los modelos configurados.

**Estado final: BLOCKED.** Falta evidencia esencial de revisión para cerrar
G00. No es PASS ni cierre del Hito 7; la implementación permanece pendiente.

## validate-delivery — revisión vigente de implementación

**Task:** Hito7 RAG educativo, implementación por fases según spec/plan/tasks.
Skill leída explícitamente en `.agents/skills/validate-delivery/SKILL.md`;
no se afirma descubrimiento automático. Informe conservado por la autorización
expresa del usuario de documentar bloqueos, evidencia y resultados; no se
modifican archivos protegidos ni se reparan funcionalidades durante la skill.

**Change reference:** feature/rag-knowledge-base,
09cc3ac3ef827b11c3e7d2255bae4a17a43c1af8; sin staging/commits/push/PR/deploy.

**Files inspected:** CONTEXT/AGENTS; product-context,technology-stack,current-state,
Memory/Rules indexes,conventions/architecture y README locales; Rules01–09 según
alwaysApply/globs; spec/plan/tasks y autorización educativa; corpus4,manifest,
index-state; todo el paquete knowledge y sus9 suites; módulos API knowledge,
roles/main y tests auth/knowledge; Compose,Dockerfile,pyproject/uv.lock/requirements,
plantillas y configuración local privada (sin mostrar secretos); UI knowledge,
app-shell,presentation,client/forward,contracts/generated y sus tests; artefactos
de calibración/recuperación/respuestas/runtime. Inventario exhaustivo y hashes
protegidos en `data/eval/rag-knowledge-base/change-audit.json`; diff tracked
revisado y archivos no rastreados revisados separadamente. Corpus4 y SDD3 eran
no rastreados preexistentes: se preservan los originales y se actualiza el SDD
aprobado con evidencia sin confundir estados históricos con implementación.

### Acceptance matrix

| Criterio | Estado | Método y evidencia |
|---|---|---|
| AC-01 | PASS | Lectura obligatoria en orden al inicio y repetida en revisión; hash CONTEXT idéntico, fuentes/Rules consultadas. |
| AC-02 | PASS | Políticas educativas, hechos US/UK separados y excepciones preservadas; autorización interna, ninguna afirmación de certificación o producción. |
| AC-03 | PASS | Paquete data/pipelines, API services/central-api y UI uis/backoffice; sin app adicional; build local instalado. |
| AC-04 | PASS | uv/pnpm, README bilingües existentes, contexto/fases/revisión y control de secretos; nueve Rules revisadas y sin cambios. |
| AC-05 | PASS | Usuario autorizó dependencias/env/Compose/storage/query/permisos/UI; CONTEXT,Memory,.agents,originales y migraciones no cambiaron. |
| AC-06 | PASS | Escaneo por valores reales de las tres claves sin coincidencias en entrega; datos educativos/fixtures sintéticos, ningún paciente; no claves en imagen/frontend. Filtro no es detector universal PHI. |
| AC-07 | FAIL para cierre | RAG64,API42,UI73,build/types y navegador PASS. Regresión ampliada: test de telemetría antiguo FAIL reproducido en HEAD anterior. Corrección2líneas pasa sólo en copia temporal; no aplicada al repositorio. No se declara suite completa PASS. |
| AC-08 | BLOCKED | F00–F06 y mediciones F07 verificadas. Revisión humana de respuestas G07, documentación final F08 y sign-off F09 pendientes. |
| AC-09 | PASS | Diff e inventario acotados al alcance aprobado; test antiguo no modificado; secretos originales conservados y cero staged. |
| AC-10 | PASS | Artefactos persistentes y comandos/resultados explícitos, fallos iniciales y límites desconocidos identificados; sin KPI o aprobación inventados. |
| AC-RAG-01 | PASS | SHA fuentes4/4 y cobertura cuerpo;14 chunks completos3/4/4/3; tests corpus/chunking. |
| AC-RAG-02 | PASS | Cinco firmas comprobadas; dimension1024/Cosine y dos modelos originales distintos; compatibility-review.json. |
| AC-RAG-03 | PASS técnico local | Index-validation real14/0calls repeat, mismoID; tests de failpoints/ownership/readers/metadatos y perfil incompatible sin recreación. Cambios/remociones de fuentes sólo en copias/fakes; no modificación de originales. No acreditada coordinación entre kernels. |
| AC-RAG-04 | PASS técnico | Retrieve umbral inclusivo,context0..5,generación separada y 1+1 verificadas; desconocidos generan abstención o fallo seguro. |
| AC-RAG-05 | PASS | Roles/área exactos,errores sin input,private,no-store,timeout/capacidad/health;42tests y API real. OpenAPI anterior y permisos idénticos salvo knowledge. |
| AC-RAG-06 | PASS | 73tests,Chrome/Axe cuatroanchos,texto inerte,keyboard,reload/desconexión y memoria; mock de presentación identificado. |
| AC-RAG-07 | BLOCKED para aceptación humana | Holdout8 congelado,Recall1.00; agente revisó13 respuestas correctas, sin sustituir revisión humana RAG-T07-03. |
| AC-RAG-08 | BLOCKED | Evidencia y README preliminares presentes; rag-design/guíaoperativa final F08 no ejecutados con G07 pendiente. |
| AC-RAG-09 | FAIL para cierre | Regresión preexistente fallida; revisión humana/sign-off final ausentes. Ningún commit/PR autorizado. |
| AC-RAG-10 | PASS | Autorizaciones respetadas y fases dependientes detenidas ante gates pendientes; .env RAG_ENABLED=false. |

### Validation commands

Todas las bases usadas aquí fueron nuevas y sintéticas, con cleanup del servidor
temporal; nunca se apuntó la suite completa al volumen existente. Los scripts
privados guardan valores sólo en memoria/entorno y no imprimen credenciales.
El adaptador de QA NullPool permite múltiples event loops en tests existentes;
no cambia el pool de la aplicación. Rutas /private/tmp son temporales; las
métricas,config,hashes y resultados resumidos quedan en data/eval y este informe.

| Comando ejecutado | Resultado / exit |
|---|---|
| `services/central-api/.venv/bin/python -m pytest data/pipelines/knowledge/tests -q` | PASS,0,64tests. |
| `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-api-regression.py` | PASS,0; pytest knowledge/auth/status42 en DB nueva. |
| `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-full-tests.py` | PASS con8SKIP,0;750tests sobre inventario aislado. |
| `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-telemetry-tests.py` | FAIL,1;126PASS/1FAIL con DB telemetry_validation y tres keyrings sintéticos. |
| `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-baseline-test.py` | Inicial FAIL,1,mismo assert5!=1 en copia anterior; propuesta local2líneas después PASS,0,1test (warning mark por copia mínima sin pyproject). |
| `podman run --rm healthcore-rag-backoffice-test:local sh -ec 'pnpm types:check && pnpm typecheck && pnpm test'` | PASS,0,73tests Node24. |
| `HC_SYNTHETIC_TESTS=1 BACKOFFICE_TEST_URL=http://127.0.0.1:13102 /opt/homebrew/opt/node@22/bin/node node_modules/@playwright/test/cli.js test tests/e2e/knowledge.spec.ts` | PASS,0,1test Chrome; CLI Node22, aplicación compilada/servida Node24. |
| `services/central-api/.venv/bin/python /private/tmp/hc-rag-acceptance-v2.py` | PASS,0; retrieval8/8 y13respuestas reales, revisión humana pendiente. |
| `PYTHONPATH=services/central-api services/central-api/.venv/bin/python /private/tmp/hc-rag-live-api.py` | PASS,0;HTTP200/403,healthconcurrente y bound512. |
| `podman build --target production -t healthcore-rag-validation-backend -f services/central-api/Dockerfile .` | PASS,0,imagen local final7225ca6a1705; sin despliegue. |
| `podman build --target test -t healthcore-rag-backoffice-test:local uis/backoffice` | PASS,0,buildNext/TypeScript y testimagef9a38d23da29. |
| `services/central-api/.venv/bin/python /private/tmp/hc-rag-audit.py` | PASS,0,60protegidos intactos,original.env/modelos iguales,no coincidencias secretas,index vacío. |
| Comparación Python de roles/snapshot/uv.lock/firmas | PASS,0; compatibility-review.json,ninguna versión previa cambiada. |
| `git diff --check` | PASS,0. Revisión incluye aparte los nuevos archivos. |

**NOT RUN / no autorizado:** commits,push,PR,despliegue,piloto,PHI,eliminar
colecciones/volúmenes,modificar originales; corrección del test antiguo en el
checkout; revisión humana y sign-off por un personaje ficticio. No se declara
E2E navegador→proxy→API→LLM completo: navegador con fixture y ASGI/proveedor
real se verifican separadamente.

### Risks

Test de telemetría desfasado confirmado,documentación F08 pendiente,aceptación
humana ausente; modelos máximos/versionespesos/retención desconocidos; métricas
pequeñas y secuenciales,noSLA; no aprobación real de Cumplimiento ni producción;
flock no portable entre kernels;imagen local Qdrant requiere adquisición en
nuevohost;bundleCA local ignorado requiere su truststore apropiado. Una cita
literal no garantiza todas las afirmaciones de un modelo para entradas futuras.

### Corrective recommendations

Revisar las13 respuestas educativas; autorizar y aplicar la corrección propuesta
del test antiguo sólo tras ampliar alcance, repetirlo; después completar F08 y
volver a validate-delivery antes del sign-off humano. La propuesta está lista en
`/private/tmp/healthcore-telemetry-test-proposal.patch`,probada en copia temporal.
La autorización adicional es necesaria por AGENTS,«archivos fuera del alcance
aprobado de la tarea»; no se pide nuevamente permiso para la implementación RAG.

**Final status: FAIL.** La validación ampliada tiene un fallo confirmado
preexistente; además faltan gates humanos y F08/F09. La skill no lo transforma
en PASS o hito terminado. El trabajo RAG disponible y sus mediciones pasan sus
checks técnicos; el cierre global sigue pendiente.

## validate-delivery — revisión posterior a la corrección de telemetría

**Task:** aplicar la solución de dos líneas aprobada por el usuario al test de
telemetría; verificar que desaparece el fallo sin cambiar comportamiento público.
**Change reference:** feature/rag-knowledge-base,HEAD09cc3ac3ef827b11c3e7d2255bae4a17a43c1af8,sin staging/commit.
**Files inspected:** contexto obligatorio/índices/conventions,Rules01–09 según
ámbito,README raíz/docs/API; test completo y diff autorizado; scripts QA aislados,
logs y telemetry-fix-validation.json; SDD y estado previo; skill validate-delivery
leída explícitamente. Se conserva el scope anterior; no revisión automática supuesta.

| Criterio | Corrección | Evidencia |
|---|---|---|
| AC-01 | PASS | Contexto obligatorio releído en orden y SHA intacto. |
| AC-02 | PASS | Hechos sintéticos/auditoría US,ningún paciente ni aprobación regulatoria ficticia. |
| AC-03 | PASS | Test existente en services/central-api,sin app/microservicio nuevo. |
| AC-04 | PASS | Rules y convenciones respetadas; sin cambios protegidos ni dependencias. |
| AC-05 | PASS | Autorización expresa del usuario para la corrección; archivos prohibidos conservados. |
| AC-06 | PASS | Diff2líneas sin secretos ni PHI; QA sólo keys/datos sintéticos,sin endpoints externos. |
| AC-07 | PASS |127tests telemetría;751base+8dedicados=759tests distintos PASS. |
| AC-08 | PASS para corrección | Hechos de negocio filtrados y HMAC regional esperado comprobados; no modifica auditoría de producción. |
| AC-09 | PASS | Únicamente test aprobado y evidencia/estado del scope vigente; diffs anteriores conservados. |
| AC-10 | PASS | Comandos exactos,logs,resultados y limitación de entornos en telemetry-fix-validation.json. |

**Validation commands:**

- `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-telemetry-tests.py`: PASS,exit0,127tests.
- `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-full-tests.py`: PASS,exit0,751tests/8SKIP explícitos de DB dedicada.
- `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-telemetry-eight-tests.py`: PASS,exit0,8tests anteriormente omitidos,sin skips.
- `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-telemetry-fixed-full-tests.py`: FAIL,exit1,758PASS/1fixture incompatible con keyrings globales. No se declara que esta ejecución pasó; configuración correcta de ambos grupos verificada por separado.
- `git diff --check`: PASS,exit0. Preservación y escaneo del diff confirmados.

Bases PostgreSQL nuevas inventario/telemetry_validation,seeds sintéticos,
keyrings general/US/UK independientes y adaptador NullPool sólo de QA;sin acceso
al volumen existente ni servicios/modelos externos. Sin cambios de producción.

**Risks:** scripts/logs privados temporales pueden caducar; resumen persistente
presente. Hito7 mantiene revisión humana G07/F08/sign-off pendientes.
**Corrective recommendations:** ninguna para esta corrección; completar los
gates pendientes del RAG cuando se aporte la revisión humana necesaria.
**Final status: PASS**, exclusivamente para la corrección autorizada del test.
La revisión global del Hito7 pasa de FAIL por telemetría a **BLOCKED**,no PASS:
AC-RAG-07/08/09 aún no tienen revisión humana,guía final y sign-off completos.
