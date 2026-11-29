"""Explicit environment configuration. Model selectors have no fallbacks."""

from dataclasses import dataclass, field
import os
from pathlib import Path
from urllib.parse import urlsplit

from .errors import ConfigurationError

COLLECTION = "healthcore_knowledge"


@dataclass(frozen=True)
class Config:
    llm_api_url: str
    llm_api_key: str = field(repr=False)
    embedding_model: str
    llm_model: str
    corpus_dir: Path
    state_dir: Path
    qdrant_url: str
    query_key: str = field(repr=False)
    index_key: str = field(repr=False)
    dimension: int
    enabled: bool = False
    min_score: float | None = None
    embedding_timeout: float = 3
    qdrant_timeout: float = 2
    generation_timeout: float = 4
    lock_timeout: float = 1
    tls_ca_file: Path | None = None

    @classmethod
    def from_env(cls, *, operator: bool = False):
        def required(name):
            value = os.environ.get(name)
            if not value or not value.strip():
                raise ConfigurationError("Required knowledge configuration is missing")
            return value
        try:
            cfg = cls(
                llm_api_url=required("LLM_API_URL"), llm_api_key=required("LLM_API_KEY"),
                embedding_model=required("EMBEDDING_MODEL"), llm_model=required("LLM_MODEL"),
                corpus_dir=Path(required("RAG_CORPUS_DIR")), state_dir=Path(required("RAG_INDEX_STATE_DIR")),
                qdrant_url=required("RAG_QDRANT_URL"), query_key=required("RAG_QDRANT_QUERY_API_KEY"),
                index_key=required("RAG_QDRANT_INDEX_API_KEY") if operator else "",
                dimension=int(required("RAG_EMBEDDING_DIMENSION")),
                enabled=os.environ.get("RAG_ENABLED", "false").lower() == "true",
                min_score=float(os.environ["RAG_MIN_SCORE"]) if os.environ.get("RAG_MIN_SCORE") else None,
                embedding_timeout=float(required("RAG_EMBEDDING_TIMEOUT")),
                qdrant_timeout=float(required("RAG_QDRANT_TIMEOUT")),
                generation_timeout=float(required("RAG_GENERATION_TIMEOUT")),
                lock_timeout=float(required("RAG_INDEX_LOCK_TIMEOUT")),
                tls_ca_file=Path(os.environ["RAG_TLS_CA_FILE"]) if os.environ.get("RAG_TLS_CA_FILE") else None,
            )
            cfg.validate(operator=operator)
            return cfg
        except (ValueError, TypeError) as error:
            raise ConfigurationError("Invalid knowledge configuration") from error

    def validate(self, *, operator=False):
        url = urlsplit(self.llm_api_url)
        qurl = urlsplit(self.qdrant_url)
        if (url.scheme != "https" or url.hostname != "llm.4geeks.ai"
                or any((url.username, url.password, url.query, url.fragment))):
            raise ConfigurationError("Unapproved model service")
        if qurl.scheme not in {"http", "https"} or qurl.hostname not in {"127.0.0.1", "localhost", "qdrant"} or any((qurl.username, qurl.password, qurl.query, qurl.fragment)):
            raise ConfigurationError("Unapproved local vector service")
        if not self.embedding_model.strip() or not self.llm_model.strip() or self.embedding_model == self.llm_model:
            raise ConfigurationError("Distinct configured models are required")
        if self.dimension <= 0 or not self.llm_api_key or not self.query_key:
            raise ConfigurationError("Invalid vector profile or credentials")
        if operator and (not self.index_key or self.index_key == self.query_key):
            raise ConfigurationError("Separate indexing credentials are required")
        if any(not 0 < v <= 30 for v in (self.embedding_timeout, self.qdrant_timeout, self.generation_timeout, self.lock_timeout)):
            raise ConfigurationError("Finite provider and lock deadlines are required")
