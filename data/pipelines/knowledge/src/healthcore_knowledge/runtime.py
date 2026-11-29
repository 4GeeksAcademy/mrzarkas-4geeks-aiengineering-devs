"""Injectable runtime without app imports, startup indexing or model calls."""

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from functools import partial

from .config import Config
from .embeddings import model_request


@dataclass
class Runtime:
    config: Config
    store: object
    model_request: object


_runtime = ContextVar("knowledge_runtime", default=None)


@contextmanager
def use_runtime(runtime):
    token = _runtime.set(runtime)
    try:
        yield runtime
    finally:
        _runtime.reset(token)


def get_runtime(*, operator=False):
    existing = _runtime.get()
    if existing is not None:
        return existing
    from .vector_store import VectorStore
    config = Config.from_env(operator=operator)
    return Runtime(config, VectorStore(config, operator=operator), partial(model_request, config))


@contextmanager
def query_runtime():
    """Close an owned query client, preserving caller-injected runtimes."""
    owned = _runtime.get() is None
    runtime = get_runtime()
    try:
        with use_runtime(runtime):
            yield runtime
    finally:
        if owned:
            runtime.store.close()
