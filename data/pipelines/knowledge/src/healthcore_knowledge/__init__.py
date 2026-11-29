"""HealthCore educational knowledge pipeline, independent of FastAPI."""

from .embeddings import embed
from .indexing import setup
from .retrieval import retrieve
from .generation import generate_answer
from .pipeline import query

__all__ = ["setup", "embed", "retrieve", "generate_answer", "query"]
