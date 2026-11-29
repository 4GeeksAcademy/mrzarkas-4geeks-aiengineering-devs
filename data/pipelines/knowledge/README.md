# HealthCore educational corpus and indexer

Four pinned Markdown policies in docs/company-knowledge-base; complete semantic
bundles preserve rules and exceptions. Shared dedicated embedding adapter,
deterministic UUIDs,complete generation publication and owned-point cleanup.
No patient records,real PHI,conversational memory or automatic startup indexing.

Install using the authoritative services/central-api uv project:

```sh
uv sync --project services/central-api --frozen
uv run --project services/central-api --no-sync python -m pytest data/pipelines/knowledge/tests -q
```

Public setup() and embed() are independent of FastAPI. Original model variables
come from the private existing .env; operator and query keys are separate.
Indexing is explicit and requires approved Qdrant/model configuration. The
original corpus bytes are never rewritten. [Español](README.es.md).

The reusable pipeline also exposes retrieve(),generate_answer() and query(). Query composes retrieval and generation once; no-context answers are generated with explicit insufficiency. Evaluation uses a frozen8-case dataset and a separate calibration split.
