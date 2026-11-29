"""One read-only POST, composing the independent pipeline in a bounded worker."""

import asyncio
import os
import threading
import time

from fastapi import APIRouter, Depends, HTTPException, Request
from starlette.concurrency import run_in_threadpool

from healthcore_knowledge import query
from healthcore_knowledge.admission import admit_question
from healthcore_knowledge.errors import InputRejected, KnowledgeError
from app.auth.dependencies import Actor
from app.core.config import get_settings
from app.error_contracts import error_responses
from .policies import knowledge_actor
from .schemas import KnowledgeQueryRequest, KnowledgeQueryResponse

router = APIRouter(prefix="/knowledge",tags=["Knowledge"])
_capacity = threading.BoundedSemaphore(1)


@router.post("/query",response_model=KnowledgeQueryResponse,responses=error_responses(401,403,413,422,503))
async def knowledge_query(body: KnowledgeQueryRequest, request: Request, actor: Actor = Depends(knowledge_actor)):
    if get_settings().app_environment not in {"development","test"} or os.environ.get("RAG_ENABLED","false").lower() != "true":
        raise HTTPException(503,"Educational knowledge queries are disabled")
    try:
        admit_question(body.question)
        budget = float(os.environ.get("RAG_REQUEST_TIMEOUT","9"))
        if not 0 < budget < 10 or os.environ.get("RAG_MAX_CONCURRENCY","1") != "1":
            raise ValueError()
    except InputRejected:
        raise HTTPException(422,"Only permitted educational policy questions are accepted") from None
    except ValueError:
        raise HTTPException(503,"Knowledge request budgets are invalid") from None
    budget -= time.monotonic() - getattr(request.state,"knowledge_received_at",time.monotonic())
    if budget <= 0:
        raise HTTPException(503,"Knowledge request deadline exceeded")
    if not _capacity.acquire(blocking=False):
        raise HTTPException(503,"Knowledge query capacity is busy")
    def work():
        try:
            return query(body.question)
        finally:
            # A timed-out HTTP waiter must not free a still-running worker slot.
            _capacity.release()
    task = asyncio.create_task(run_in_threadpool(work))
    task.add_done_callback(lambda future: future.exception() if not future.cancelled() else None)
    try:
        answer = await asyncio.wait_for(asyncio.shield(task),timeout=budget)
        if await request.is_disconnected():
            raise HTTPException(503,"Knowledge response discarded")
        return KnowledgeQueryResponse(answer=answer)
    except InputRejected:
        raise HTTPException(422,"Only permitted educational policy questions are accepted") from None
    except (KnowledgeError, TimeoutError):
        raise HTTPException(503,"Knowledge query is unavailable") from None
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503,"Knowledge response is unavailable") from None
