"""Read-only retrieval with complete index verification and inclusive cutoff."""

import math

from .admission import admit_question
from .embeddings import embed
from .errors import InputRejected, IndexNotReady
from .indexing import lock, state
from .runtime import get_runtime, use_runtime


def retrieve(query: str, *, k: int = 5, min_score: float) -> list[dict]:
    question = admit_question(query)
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= 5:
        raise InputRejected("Retrieval limit must be between one and five")
    if isinstance(min_score, bool) or not isinstance(min_score, (int, float)) or not math.isfinite(min_score) or not -1 <= min_score <= 1:
        raise InputRejected("Finite cosine cutoff required")
    runtime = get_runtime()
    if not runtime.config.enabled:
        raise IndexNotReady("Educational knowledge queries are disabled")
    with use_runtime(runtime), lock(runtime.config.state_dir / "readers.lock", exclusive=False, timeout=runtime.config.lock_timeout):
        pointer = state(runtime)
        generation, fingerprint = pointer["index_generation"], pointer["embedding_fingerprint"]
        expected = {c["chunk_id"]: c for c in pointer["chunks"]}
        runtime.store.ensure(runtime.config.dimension)
        if runtime.store.payloads(generation, fingerprint) != expected:
            raise IndexNotReady("Complete vector generation is unavailable")
        candidates = runtime.store.search(embed(question), k, generation, fingerprint)
        normalized = []
        for point in candidates:
            identifier = str(point.id)
            if identifier not in expected or point.payload != expected[identifier] or not math.isfinite(point.score):
                raise IndexNotReady("Retrieved provenance or score is invalid")
            if point.score >= min_score:
                normalized.append((point.score, identifier, dict(point.payload)))
        normalized.sort(key=lambda p: (-p[0], p[1]))
        if state(runtime)["index_generation"] != generation:
            raise IndexNotReady("Index changed during retrieval")
        return [payload for _, _, payload in normalized[:k]]
