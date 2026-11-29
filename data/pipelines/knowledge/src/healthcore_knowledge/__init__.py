"""Educational corpus preparation and explicit indexing."""
from .embeddings import embed
from .indexing import setup
__all__ = ["setup", "embed"]
