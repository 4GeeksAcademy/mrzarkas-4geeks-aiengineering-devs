
Local Compose now starts Qdrant by default with RAG_ENABLED=true in the existing .env; template default remainsfalse. See the [one-command local start](../../../docs/specs/rag-knowledge-base/default-compose-start.md).
# HealthCore educational knowledge pipeline

Single reusable Python package in `data/pipelines`, independent of FastAPI.
Four byte-pinned 4Geeks policies,14 complete semantic bundles (3/4/4/3),
explicit setup, dedicated shared embedding adapter, threshold retrieval,
separate generation and one retrieval + one generation per query.
No patient records, PHI, persistent conversation memory or automatic indexing.

[Español](README.es.md) · [Design and evidence](../../../docs/rag/rag-design.md)
· [Educational authorization](../../../docs/specs/rag-knowledge-base/educational-scope-authorization.md)
· [Human answer review](../../../docs/specs/rag-knowledge-base/human-answer-review.md).
G07 accepts insufficient evidence for Documento A and exactly24h; neither
source is amended. Technical delivery and final human sign-off are separate.

## Install and offline verification

Python3.12,uv0.8.22. The authoritative uv project is `services/central-api`;
no second Python dependency manager. Commands below run from the monorepo root.
Existing dependency versions are preserved; new direct pins are markdown-it-py4.0.0,
httpx0.28.1 and qdrant-client1.16.0; build requires hatchling1.28.0.

```sh
uv sync --project services/central-api --frozen
uv run --project services/central-api --no-sync python -m pytest data/pipelines/knowledge/tests -q
```

These tests use mocks/copied fixtures and make no paid/provider calls or shared
DB mutations. Inspect four-source admission and bundle counts without networking:

```sh
uv run --project services/central-api --no-sync python - <<'PYCODE'
from pathlib import Path
from healthcore_knowledge.chunking import prepare_corpus
manifest, chunks = prepare_corpus(Path("docs/company-knowledge-base"))
print({"chunks": len(chunks), "sources": len(manifest["sources"])})
PYCODE
```

## Private local configuration

Keep the existing `.env`; never replace it with the template or print it.
Use exactly LLM_API_URL,LLM_API_KEY,EMBEDDING_MODEL,LLM_MODEL already present.
Only pipeline/query settings are added. `.env.example` contains no real keys.

| Setting | Value for the verified educational profile |
|---|---|
| RAG_CORPUS_DIR / RAG_INDEX_STATE_DIR | docs/company-knowledge-base / data/process/rag-knowledge |
| RAG_QDRANT_URL / RAG_QDRANT_PORT | http://127.0.0.1:16333 /16333 |
| RAG_QDRANT_VOLUME_NAME | healthcore-rag-validation_rag-qdrant-data,existing external indexed volume. |
| RAG_QDRANT_INDEX_API_KEY / RAG_QDRANT_QUERY_API_KEY | Separate operator/read-only keys, generated privately; never commit. |
| RAG_EMBEDDING_DIMENSION / RAG_MIN_SCORE | 1024 /0.42578167, measured for the pinned corpus/models only. |
| RAG_EMBEDDING_TIMEOUT / RAG_QDRANT_TIMEOUT | 3s /2s per operation |
| RAG_GENERATION_TIMEOUT / RAG_INDEX_LOCK_TIMEOUT | 4s /1s |
| RAG_REQUEST_TIMEOUT / RAG_MAX_CONCURRENCY | 9s /1 worker per API process |
| RAG_ENABLED | false by default; opt-in education-only queries. |
| RAG_TLS_CA_FILE / RAG_CONTAINER_TLS_CA_FILE | Approved native CA file /read-only container mount; unset uses system trust. |

The local CA bundle is Git-ignored. See [TLS](../../../infra/local-rag/README.md).
Never disable TLS, reuse JWT as provider/vector key or send operator keys to the
API/browser. Native relative paths are rooted at the monorepo working directory;
container mounts and paths are defined by Compose. No secret-bearing env files
are copied into build contexts or images.

## Explicit local indexing — opt-in network/storage operation

Requires the approved local Qdrant1.16.2 image already available,distinct vector
keys and configured original model service. Uses only the isolated knowledge
service/project; does not initialize the existing PostgreSQL stack.

```sh
podman compose stop backend
podman compose up -d qdrant
uv run --project services/central-api --no-sync --env-file .env healthcore-knowledge-index
podman compose up -d --no-deps backend
```

The backend is stopped before native indexing so no VM reader runs concurrently; this is an explicit maintenance operation. The regular prepared application starts with `podman compose up -d`.


Collection `healthcore_knowledge`,Cosine1024; CLI prints metadata only. Repeat
reuses the complete generation with zero embeddings. It never recreates an
incompatible collection. Only own obsolete educational points may be cleaned.
Do not delete collections/volumes or run down -v. Changing/removing a source
requires new admission,pins and evaluation; current corpus validation rejects it.

Publication uses writer/readers flock,verified complete generations and fsync/
atomic rename. Readers pin generation and discard stale answers. Concurrent
operator/API require the same kernel/local filesystem: native macOS and a Podman
VM bind mount are not a verified shared lock domain. Use the same execution domain
or stop readers during indexing; no multihost/distributed locking is implemented.

## Opt-in retrieval evaluation

The frozen8-case dataset contains two questions per source and literal gold refs.
Cutoff is from a different8positive/4negative split; never tune it on acceptance.
This command performs8 live embeddings,uses the read key only and prints metrics:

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

Expected measured course Recall@3=8/8=1.00; failures invalidate a run and empty
retrieval counts as0. A future result is measured anew,not assumed from this file.
Classic recall and evidence groups are reported separately by the harness.

## Opt-in educational query

This sample makes one embedding + one generation call; no automatic retry/history:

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

Empty evidence still goes through generation and must abstain. JSON/citations,
critical exceptions and freshness are validated. Provider limits/weight versions/
retention are unknown;512 answer tokens and local deadlines are operational bounds,
not maximum provider capabilities or SLA. Literal evidence does not prove universal
faithfulness. Never include patients,personal identifiers or clinical questions.

## API, UI and recovery

POST `/knowledge/query` returns only answer; admin/technology and patientAccess
responsibleArea allowed. See [API](../../../services/central-api/README.md) and
[UI](../../../uis/backoffice/README.md) for private server configuration/session.
Response states and403/422/503 are distinct; manual retry only. No query URL/history.

If disabled,stale,missing,mismatched or unavailable: keep queries disabled,preserve
volume/pointer,inspect metadata and rerun explicit setup only against approved
sources. No automatic rollback/recreation. An old pointer may be restored only
under locks after verifying all source/profile/point data; cleaned generations
are not recoverable merely from that pointer.

[Current delivery evidence](../../../docs/specs/rag-knowledge-base/implementation-status.md)
records tests,remaining sign-off and limitations. No pilot,production,commit,PR
or deployment authorization is implied by these commands.
