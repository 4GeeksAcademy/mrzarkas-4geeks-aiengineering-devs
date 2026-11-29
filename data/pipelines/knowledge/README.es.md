# Corpus e indexador educativo de HealthCore

Cuatro políticas Markdown con hashes fijados en docs/company-knowledge-base.
Unidades semánticas completas,embeddings dedicados compartidos,UUIDs deterministas,
generaciones completas ylimpieza sólo de puntos propios. Sin pacientes,PHI,
memoria conversacional ni indexación automática al arrancar.

Instalar con el proyecto uv autoritativo services/central-api:

```sh
uv sync --project services/central-api --frozen
uv run --project services/central-api --no-sync python -m pytest data/pipelines/knowledge/tests -q
```

setup() yembed() públicos e independientes de FastAPI. Variables originales
del.env privado,claves distintas de operador/consulta. Indexación explícita con
Qdrant/modelos aprobados. No se reescriben originales. [English](README.md).

El pipeline también expone retrieve(),generate_answer() yquery(). Compone recuperación ygeneración una vez;sin contexto se genera insuficiencia explícita. Evaluación con8casos congelados ycalibración separada.
