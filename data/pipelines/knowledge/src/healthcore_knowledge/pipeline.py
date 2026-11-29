"""Single query composition, no history, tools or automatic indexing."""

import logging
import time

from .admission import admit_question
from .generation import generate_answer
from .retrieval import retrieve
from .runtime import query_runtime
from .indexing import lock, state
from .errors import IndexNotReady

logger = logging.getLogger("healthcore.knowledge.metrics")


def query(question: str) -> str:
    question = admit_question(question)
    with query_runtime() as runtime:
        if not runtime.config.enabled or runtime.config.min_score is None:
            raise IndexNotReady("Calibrated educational knowledge queries are unavailable")
        with lock(runtime.config.state_dir / "readers.lock", exclusive=False, timeout=runtime.config.lock_timeout):
            start = time.monotonic()
            generation = state(runtime)["index_generation"]
            retrieval_start = time.monotonic()
            context = retrieve(question, k=5, min_score=runtime.config.min_score)
            retrieval_seconds = time.monotonic() - retrieval_start
            generation_start = time.monotonic()
            answer = generate_answer(question, context)
            generation_seconds = time.monotonic() - generation_start
            if state(runtime)["index_generation"] != generation:
                raise IndexNotReady("Knowledge source revision changed during query")
            logger.info("query_complete dimension=%d chunks=%d retrieval_seconds=%.4f generation_seconds=%.4f total_seconds=%.4f",
                        runtime.config.dimension,len(context),retrieval_seconds,generation_seconds,time.monotonic()-start)
            return answer
