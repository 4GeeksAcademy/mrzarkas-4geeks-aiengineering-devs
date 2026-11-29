# HealthCore — Diseño y operación del RAG educativo

## Aceptación final del ejercicio — 2026-11-29

Hito 7 educativo cerrado con aceptación humana del responsable del proyecto.
**Modo oscuro: no aplica**, por decisión expresa del usuario; se mantiene la
paleta clara existente. [Registro de aceptación](../specs/rag-knowledge-base/human-final-acceptance.md)
y [validate-delivery final](../specs/rag-knowledge-base/final-delivery-review.md).
Esta actualización resuelve las referencias históricas al sign-off pendiente.


## Actualización de arranque local — 2026-11-29

La petición posterior delusuario autoriza `podman compose up -d` conRAG disponible.
El.env local activaRAG;Qdrant arranca por defecto bajohealthcore-inventory-validation
yreutiliza como externo elvolumen indexadohealthcore-rag-validation_rag-qdrant-data.
Se mantiene lainicialización explícita delíndice:startup no hace setup ni llamadas
amodelos. APIespera /readyz durantearranque;healthruntime permanece independiente.
pull_policy:build yCOMPOSE_PARALLEL_LIMIT1 incorporan código actual sinbuilds
Next simultáneos. [Informe yE2E real](../specs/rag-knowledge-base/default-compose-start.md).
Datos,modelos,secretos ypermisos preservados. Medidas yestados deshabilitados
anteriores describen F00–F08;ya no son elestado deactivación deesta máquina.
En ese momento no se había concedido sign-off humano; la aceptación posterior consta arriba. Producción sigue fuera de alcance.


Fecha: 2026-11-29. Implementación del SDD aprobado en
[spec/plan/tasks](../specs/rag-knowledge-base/spec.md). Las mediciones se obtuvieron
el 28 de noviembre; la [revisión humana](../specs/rag-knowledge-base/human-answer-review.md)
se recibió el 29. El sign-off final del ejercicio se registró posteriormente y está enlazado arriba. No autoriza pacientes,
PHI, piloto, producción ni certifica HIPAA/UK GDPR.

## Arquitectura implementada

```mermaid
flowchart LR
  C[Cuatro políticas educativas] --> S[setup explícito]
  S --> E[Modelo de embeddings]
  E --> Q[Qdrant local]
  B[Backoffice: pregunta en memoria] --> A[POST /knowledge/query]
  A --> P[query: admisión y lectura fijada]
  P --> R[retrieve: embedding y búsqueda]
  R --> Q
  R --> G[generate_answer: modelo de generación]
  G --> V[Validación de citas y reglas críticas]
  V --> B
```

El único paquete reutilizable es `data/pipelines/knowledge`, instalado como
dependencia local del proyecto uv `services/central-api`. No importa FastAPI.
El backoffice existente usa `/next/knowledge`; la API conserva su límite en
`services/central-api`. La web pública no incluye esta interfaz.

| Función pública síncrona | Responsabilidad |
|---|---|
| `setup() -> None` | Indexación explícita, publicación y limpieza de puntos propios obsoletos. |
| `embed(text: str) -> list[float]` | Mismo modelo y normalización para documentos y consultas. |
| `retrieve(query: str, *, k: int = 5, min_score: float) -> list[dict]` | Admisión, verificación de generación completa, búsqueda y cutoff inclusivo. |
| `generate_answer(question: str, context: list[dict]) -> str` | Generación independiente; JSON interno, citas literales y controles críticos. |
| `query(question: str) -> str` | Una recuperación y una generación; sin historial ni indexación automática. |

La generación se ejecuta también con contexto vacío y debe reconocer insuficiencia.
Las funciones fallan de forma explícita ante estado incompatible o proveedor no
disponible. No se devuelven vectores ni hits crudos como respuesta al usuario.

## Corpus, fragmentos y procedencia

Sólo se admiten estos cuatro archivos de `docs/company-knowledge-base`, byte a
byte contra los hashes fijados. No se modificaron sus originales académicos.

| Fuente | Chunks | SHA256 |
|---|---:|---|
| insurance-coverage | 3 | `5334c9b316c3c02e1366e3bf90f583006927ee8e4e164dce154d7c5e098cd582` |
| appointment-policy | 4 | `726f13b3553061a4bab9850f1683063545540d7393fe7054de3171b873658b44` |
| referral-process | 4 | `2b6478da23aaf7b265c7f0eb7280c01c55979ef2fd0cf30deb4830c401e7e39b` |
| new-patient-checklist | 3 | `c8301ebc2a10eeb737f14e0367b1e9402c99aa8024e767a1cdc32dca8b585b92` |

Chunker `healthcore-policy-bundles-v1`: AST Markdown y anclas literales revisadas,
14 unidades completas. Se repite sólo el título. La concatenación de cuerpos
reconstruye todo el cuerpo original, incluidos espacios y continuaciones.
Cargo/exenciones, listas, cuatro pasos de referencia y condiciones permanecen
juntos. No hay truncado ni división arbitraria por tamaño. Fuentes adicionales,
modificadas, ausentes o symlinks se rechazan.

`manifest.json` y `chunks.jsonl` son preparación sin indexar; el estado publicado
es `data/process/rag-knowledge/index-state.json`. El payload contiene empresa,
idioma, alcance educativo, source ID/hash, sección/ancla, líneas, texto/hash,
versión del chunker, propietario, fingerprint y generación. IDs UUIDv5 deterministas
derivan de todo ese payload. El fingerprint incluye URL/modelo de embeddings,
dimensión, normalizador `unicode-nfc-strip-v1`, Cosine y versión observada del
gateway; excluye clave y modelo generativo. Una versión de pesos no publicada
por el proveedor no se presenta como conocida ni se detecta automáticamente.

## Modelos y parámetros observados

Se usan exactamente las cuatro variables del `.env` existente: `LLM_API_URL`,
`LLM_API_KEY`, `EMBEDDING_MODEL` y `LLM_MODEL`. No hay fallback ni credenciales
alternativas. La URL/clave no se copian a documentación o frontend.

| Parámetro | Valor y alcance |
|---|---|
| EMBEDDING_MODEL | `madrid-spain/openrouter/perplexity/pplx-embed-v1-0.6b` |
| LLM_MODEL | `madrid-spain/opnerouter/openai/gpt-6-luna` — ID original exacto, incluido `opnerouter`. |
| Protocolo observado | LiteLLM 1.108.12, `/embeddings` y `/chat/completions`, TLS verificado. |
| Qdrant servidor / SDK | 1.16.2 / qdrant-client 1.16.0. |
| Colección / dimensión / métrica | `healthcore_knowledge` / 1024 finitas / Cosine. |
| min_score | **0.42578167**, inclusivo; congelado en calibración separada. |
| k | query usa5; evaluación usa3; interfaz pública permite1..5. |
| Normalización | Unicode NFC y strip, idéntica en documentos y consultas. |
| Generación | JSON object y `max_tokens=512` aceptados por el servicio; no es su máximo. |
| Dependencias directas añadidas | markdown-it-py4.0.0, httpx0.28.1, qdrant-client1.16.0; hatchling1.28.0 para build del paquete. |
| Herramientas verificadas | Python3.12, uv0.8.22, Node24 y pnpm10.18.3; versiones previas del lock conservadas. |

Máximos de input/contexto del proveedor, versiones exactas de pesos, retención,
subprocesadores, coste y garantías no se conocen. No se inventan temperatura,
seed, ubicación sanitaria del proveedor o aprobación real de Cumplimiento.

## Publicación, fallos y recuperación

Qdrant local usa proyecto `healthcore-rag-validation`, red interna y volumen
propio `healthcore-rag-validation_rag-qdrant-data`, puerto loopback16333. Compose
fija `localhost/qdrant/qdrant:v1.16.2` con `pull_policy: never`: en otro host debe
existir/importarse una imagen verificable de esa versión antes de arrancar.
La imagen local fue verificada; no se desactivó TLS para obtener una imagen.

Indexador: clave de operador distinta de la clave read-only. API: sólo clave de
lectura. La prueba real de escritura con la clave de consulta obtuvo403.
Nunca se borra o recrea una colección incompatible: falla y requiere decisión
explícita sobre un nuevo entorno autorizado.

1. `writer.lock` impide escritores concurrentes; `readers.lock` coordina publicación.
2. Se prepara y verifica toda la generación candidata antes de publicar.
3. Se revalida el corpus y se publica el pointer con fsync y rename atómico.
4. Se limpia únicamente `company=healthcore`, `usage_scope=educational`,
   `pipeline_owner=healthcore-knowledge-v1` y generación distinta de la publicada.
5. Cada consulta fija la generación y comprueba fuentes/payloads antes y después
   del proveedor; un cambio durante generación descarta la respuesta.

La repetición verificada dejó14 puntos y los mismos IDs: primera9.4735s/14
embeddings; segunda0.0216s/0embeddings. Fallos parciales, perfil incompatible,
fuente retirada/cambiada y readers se prueban con mocks/copias sintéticas; no
se retiraron originales ni se cambiaron modelos reales para simularlos.

Rollback operativo: mantener consultas deshabilitadas y conservar pointer,
colección y volumen. Una generación anterior completa sólo puede restaurarse
tras verificar corpus/fingerprint/puntos bajo los mismos locks. No existe una
CLI de rollback automática; no se promete recuperar puntos ya limpiados.
Con este corpus cerrado, cambiar o retirar una fuente exige nueva admisión,
pin/chunker/gold y evaluación autorizados; `setup` actual rechazará la fuente.

`flock` requiere almacenamiento local y el mismo kernel para lectores/escritor.
No se acredita coordinación entre macOS nativo y la VM de Podman mediante bind
mounts. Para indexación concurrente, ejecutar operador y API en el mismo kernel,
o parar lectores durante indexación nativa/VM. No se certifica un rollout multihost.

## Contrato, permisos y privacidad

POST `/knowledge/query`: sólo `{ "question": "..." }`; HTTP200 sólo
`{ "answer": "..." }`. Admin y technology permitidos; responsibleArea sólo
patientAccess, ID sintético existente `00000000-0000-0000-0000-000000000203`.
El resto de capabilities y contratos anteriores permanece idéntico. Respuestas
401/403/413/422/503 son seguras; private,no-store y nosniff en éxito/error.

Admisión: políticas educativas, hasta512 caracteres/2048bytes UTF-8; body y
respuesta de proveedor hasta65536bytes. Rechaza marcadores sensibles/intención
clínica/inyección/URLs y no consulta enlaces ni herramientas. Es un filtro
restrictivo, no un detector universal de PHI. Generación valida formato, citas
literales en los hits, números y excepciones críticas; una cita válida no
demuestra todas las afirmaciones posibles de un LLM.

Backoffice: sólo POST exacto como lectura, Bearer, guardas de duplicados,
retry manual, loading/error/answer separados, texto inerte y memoria de componente.
Desconexión/401/reload limpia sesión y descarta respuestas tardías. El proxy
sanitiza errores y no altera la incertidumbre de las escrituras anteriores.

No se guardan preguntas/respuestas en historial, logs, traces ni telemetría.
`healthcore.knowledge.metrics` emite conteos y duraciones sin contenido. Los
artefactos evaluativos contienen sólo preguntas y respuestas educativas
congeladas para revisión autorizada; no son historial de consultas de usuarios.

## Límites locales y rendimiento

| Límite | Valor local |
|---|---:|
| Embedding / Qdrant / generación / locks | 3s / 2s por operación / 4s / 1s |
| Endpoint / proxy / navegador | 9s / 10s / 15s |
| Worker síncrono fuera del event loop | 1 por proceso API |
| Respuesta generativa interna / contrato API | 4096 caracteres antes de footer / 8192 |

Recepción del cuerpo consume el presupuesto del endpoint. Timeout del waiter
no libera un worker todavía activo; desconexión descarta respuesta. Las llamadas
siguen acotadas; no se afirma cancelación instantánea de I/O síncrono. `/health`
no depende de Qdrant y respondió durante la consulta real.

[Runtime](../../data/eval/rag-knowledge-base/runtime-report.json): ASGI con Qdrant
y modelos reales, consulta2.7251s, health200/0.0021s, bound512caracteres200/2.181s.
[Batería](../../data/eval/rag-knowledge-base/answer-quality-report.json): N13
secuenciales, 1.941..3.333s por consulta. No son SLA ni percentiles robustos.
Navegador/Axe se probó con fixture de presentación separado; no se afirma una
prueba completa navegador→proxy→API→LLM bajo carga.

## Evaluación y lagunas de las fuentes

[Gold](../../data/eval/test-queries.json): E01..E08, dos casos por documento,
hashes y selectores literales congelados antes de calibrar. Split independiente
8positivos/4negativos para elegir el cutoff por utilidad balanceada; jamás se
ajustó con las ocho consultas de aceptación. Seeds del proveedor no disponibles.

Course Recall@3 = consultas con al menos una referencia relevante en top3
filtrado / todas las consultas: **8/8=1.00**, supera0.80. Classic recall y todos
los grupos de evidencia también1.00. Hits vacíos valen0 y no se eliminan de N;
errores invalidan la ejecución completa. Las referencias se resuelven contra la
generación por source SHA y selector; no se fabrican IDs de gold.

La generación se revisó además sobre8positivas+5incertidumbres. El usuario
consideró correctas las respuestas y señaló estos vacíos:

- **Documento A:** no está identificado; no se inventa qué documento es.
- **Exactamente24h:** la política sólo define menos/más de24h; no se inventa cargo.

Estas dos abstenciones son el resultado esperado del SDD, no una regla de negocio
nueva. [Revisión humana registrada](../specs/rag-knowledge-base/human-answer-review.md).
G07 cerrado con esas observaciones. Revisión de citas, pruebas y feedback humano
no acreditan faithfulness universal ni autorización de Cumplimiento.

Evidencia adicional: [índice](../../data/eval/rag-knowledge-base/index-validation.json),
[calibración](../../data/eval/rag-knowledge-base/calibration-results.json),
[retrieval](../../data/eval/rag-knowledge-base/retrieval-report.json),
[compatibilidad](../../data/eval/rag-knowledge-base/compatibility-review.json),
[telemetría corregida](../../data/eval/rag-knowledge-base/telemetry-fix-validation.json).
Resultados iniciales rechazados y diagnóstico se conservan como historia.

## Reproducción local y entrega

La [guía del paquete](../../data/pipelines/knowledge/README.es.md) proporciona
comandos de instalación, preparación, indexación y evaluación; la [API](../../services/central-api/README.es.md)
describe la entrada HTTP y el [backoffice](../../uis/backoffice/README.es.md)
su sesión. Sólo cuatro variables de modelos originales, sin publicar claves.
CA locales: [transporte TLS](../../infra/local-rag/README.es.md). No usar verify=false.

F08 documenta parámetros reales y operación. F09 revisión técnica registra tests,
diff y aceptación en el [estado de entrega](../specs/rag-knowledge-base/implementation-status.md).
Commit/push/PR/deploy no realizados ni autorizados; sign-off humano final todavía
pendiente. No se modifica CONTEXT,Memory Bank,.agents ni originales del corpus.
