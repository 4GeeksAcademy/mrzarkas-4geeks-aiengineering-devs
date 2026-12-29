FROM python:3.12-slim AS base

RUN pip install --no-cache-dir uv==0.8.22

WORKDIR /workspace/services/central-api

COPY services/central-api/pyproject.toml services/central-api/uv.lock services/central-api/requirements.txt ./
COPY services/central-api/app ./app
COPY services/central-api/alembic.ini ./alembic.ini
COPY services/central-api/alembic ./alembic
COPY data/pipelines/knowledge /workspace/data/pipelines/knowledge
COPY data/pipelines/business_performance /workspace/data/pipelines/business_performance

FROM base AS production

# Install the project itself so [project.scripts] creates seed-catalogs.
RUN uv export --frozen --no-dev --no-emit-local --no-header --output-file /tmp/requirements.txt --quiet \
    && tail -n +3 requirements.txt | cmp - /tmp/requirements.txt \
    && uv venv \
    && uv pip install -r requirements.txt \
    && uv sync --frozen --no-dev

EXPOSE 8000
CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM base AS test

COPY services/central-api/tests ./tests
RUN uv sync --frozen

CMD ["uv", "run", "--no-sync", "pytest", "-q"]
