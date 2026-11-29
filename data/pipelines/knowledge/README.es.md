
Compose local arranca Qdrant por defecto con RAG_ENABLED=true en el .env existente; plantilla mantienefalse. Ver [arranque local con un comando](../../../docs/specs/rag-knowledge-base/default-compose-start.md).
# Pipeline educativo de conocimiento de HealthCore

Paquete Python único en `data/pipelines`,independiente de FastAPI. Cuatro políticas
originales con hashes fijados,14 unidades completas (3/4/4/3),setup explícito,
embeddings compartidos entre documentos/consultas,retrieval con umbral,generación
separada y una recuperación + una generación por query. Sin pacientes,PHI,
historial persistente ni indexación automática.

[English](README.md) · [Diseño y evidencia](../../../docs/rag/rag-design.md)
· [Autorización educativa](../../../docs/specs/rag-knowledge-base/educational-scope-authorization.md)
· [Revisión humana](../../../docs/specs/rag-knowledge-base/human-answer-review.md).
G07 registra falta de evidencia para Documento A y exactamente24h,sin modificar
fuentes. Revisión técnica y sign-off humano final son pasos distintos.

## Instalación y comprobación offline

Python3.12,uv0.8.22. Proyecto uv autoritativo `services/central-api`,sin segundo
gestor Python. Todos los comandos siguientes se ejecutan desde la raíz del monorepo.
Versiones previas conservadas; pins nuevos markdown-it-py4.0.0,httpx0.28.1,
qdrant-client1.16.0 y hatchling1.28.0 para construir el paquete.

```sh
uv sync --project services/central-api --frozen
uv run --project services/central-api --no-sync python -m pytest data/pipelines/knowledge/tests -q
```

Tests con mocks/copias,sin llamadas a proveedores ni cambios en bases compartidas.
Verificar admisión/cobertura/conteos sin red:

```sh
uv run --project services/central-api --no-sync python - <<'PYCODE'
from pathlib import Path
from healthcore_knowledge.chunking import prepare_corpus
manifest, chunks = prepare_corpus(Path("docs/company-knowledge-base"))
print({"chunks": len(chunks), "sources": len(manifest["sources"])})
PYCODE
```

## Configuración local privada

Conservar el `.env` existente; no sustituirlo por la plantilla ni imprimirlo.
Usar exactamente LLM_API_URL,LLM_API_KEY,EMBEDDING_MODEL y LLM_MODEL originales.
Sólo se añaden parámetros del pipeline. `.env.example` no contiene claves reales.

| Variable | Valor para el perfil educativo verificado |
|---|---|
| RAG_CORPUS_DIR / RAG_INDEX_STATE_DIR | docs/company-knowledge-base / data/process/rag-knowledge |
| RAG_QDRANT_URL / RAG_QDRANT_PORT | http://127.0.0.1:16333 /16333 |
| RAG_QDRANT_VOLUME_NAME | healthcore-rag-validation_rag-qdrant-data,volumen externo existente ya indexado. |
| RAG_QDRANT_INDEX_API_KEY / RAG_QDRANT_QUERY_API_KEY | Claves privadas distintas operador/read-only; nunca en Git. |
| RAG_EMBEDDING_DIMENSION / RAG_MIN_SCORE | 1024 /0.42578167,medidos para estos modelos y corpus. |
| RAG_EMBEDDING_TIMEOUT / RAG_QDRANT_TIMEOUT | 3s /2s por operación |
| RAG_GENERATION_TIMEOUT / RAG_INDEX_LOCK_TIMEOUT | 4s /1s |
| RAG_REQUEST_TIMEOUT / RAG_MAX_CONCURRENCY | 9s /1worker por proceso API |
| RAG_ENABLED | false por defecto; consultas educativas opt-in. |
| RAG_TLS_CA_FILE / RAG_CONTAINER_TLS_CA_FILE | Bundle CA nativo aprobado /mount RO del contenedor; vacíos usan trust del sistema. |

Bundle local ignorado por Git; [TLS](../../../infra/local-rag/README.es.md).
No desactivar TLS,reutilizar JWT como clave de proveedor/vector ni dar clave de
operador a API/navegador. Rutas nativas relativas a la raíz; mounts/rutas de
contenedor en Compose. Env con secretos excluidos de build/imágenes.

## Indexación local explícita — operación opt-in con red/almacenamiento

Requiere imagen local Qdrant1.16.2 disponible,claves vectoriales independientes
y servicio/modelos originales configurados. Sólo levanta conocimiento aislado,
sin inicializar el PostgreSQL existente.

```sh
podman compose stop backend
podman compose up -d qdrant
uv run --project services/central-api --no-sync --env-file .env healthcore-knowledge-index
podman compose up -d --no-deps backend
```

Se para backend antes de indexar nativamente para evitar lectores VM concurrentes; es una operación explícita de mantenimiento. La aplicación ya preparada arranca con `podman compose up -d`.


Colección `healthcore_knowledge`,Cosine1024; CLI sólo imprime metadata.
Repetición reutiliza generación completa con0embeddings. Colección incompatible
falla sin recreación. Limpieza sólo puntos educativos propios obsoletos. Nunca
borrar colecciones/volúmenes ni ejecutar down -v. Cambiar/retirar fuentes exige
nueva admisión,pins y evaluación; el validador actual lo rechaza.

Publicación con writer/readers flock,generaciones completas verificadas y
fsync/rename atómico. Lectores fijan generación y descartan respuestas stale.
Operador/API concurrentes requieren mismo kernel/filesystem local: macOS nativo
y bind mount de VM Podman no acreditan locks compartidos. Usar el mismo dominio
o parar lectores durante indexación; no existe lock distribuido/multihost.

## Evaluación de recuperación opt-in

Dataset congelado8casos,dos por fuente y referencias literales. Cutoff elegido
con otro split8positivos/4negativos; no ajustarlo con aceptación. Este comando
hace8embeddings reales,usa sólo clave read-only e imprime métricas:

```sh
uv run --project services/central-api --no-sync --env-file .env python - <<'PYCODE'
import os
from dataclasses import replace
from pathlib import Path
from healthcore_knowledge.runtime import get_runtime
from healthcore_knowledge.evaluation import load_dataset, measure_retrieval
os.environ.pop("RAG_QDRANT_INDEX_API_KEY", None)
run = get_runtime()
run.config = replace(run.config, enabled=True)
try:
    result = measure_retrieval(load_dataset(Path("data/eval/test-queries.json")),
                               run, min_score=run.config.min_score)
    print({k: result[k] for k in ("n", "course_recall_at_3", "min_score")})
finally:
    run.store.close()
PYCODE
```

Course Recall@3 observado8/8=1.00. Errores invalidan la ejecución y hits vacíos
valen0; no se elimina un caso de N. Un resultado futuro debe medirse de nuevo,
no asumirse de esta guía. Harness separa classic recall y grupos de evidencia.

## Consulta educativa opt-in

Este ejemplo realiza1embedding+1generación,sin retries automáticos ni historial:

```sh
uv run --project services/central-api --no-sync --env-file .env python - <<'PYCODE'
import os
from dataclasses import replace
from healthcore_knowledge import query
from healthcore_knowledge.runtime import get_runtime, use_runtime
os.environ.pop("RAG_QDRANT_INDEX_API_KEY", None)
run = get_runtime()
run.config = replace(run.config, enabled=True)
try:
    with use_runtime(run):
        print(query("¿Aceptan Medicaid en Georgia?"))
finally:
    run.store.close()
PYCODE
```

Con evidencia vacía también genera y debe abstenerse. Se validan JSON,citas,
excepciones críticas y frescura. Máximos del proveedor/versiones de pesos/
retención desconocidos;512tokens y deadlines son límites operativos locales,
no máximos o SLA. Cita literal no acredita faithfulness universal. No introducir
pacientes,identificadores personales ni preguntas clínicas.

## API, UI y recuperación

POST `/knowledge/query` sólo devuelve answer; roles admin/technology y
responsibleArea de patientAccess. [API](../../../services/central-api/README.es.md)
y [UI](../../../uis/backoffice/README.es.md) explican configuración privada/sesión.
Estados y403/422/503 distintos,retry manual,sin query URL ni historial.

Ante disabled/stale/missing/mismatch/unavailable: mantener deshabilitado,
conservar volumen/pointer,inspeccionar metadata y repetir setup explícito sólo
con fuentes aprobadas. Sin rollback/recreación automática. Restaurar pointer
anterior requiere locks y verificar fuente/perfil/puntos; pointer no recupera
una generación ya limpiada.

[Entrega vigente](../../../docs/specs/rag-knowledge-base/implementation-status.md)
registra pruebas,límites y sign-off pendiente. Estos comandos no autorizan
piloto,producción,commit,PR ni despliegue.
