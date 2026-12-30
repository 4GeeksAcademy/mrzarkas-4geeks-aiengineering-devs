"""Classify recoverable IO failures without inspecting or logging payloads."""
from sqlalchemy.exc import DBAPIError


def is_transient_failure(error: BaseException) -> bool:
    """Follow wrapped causes: sanitizing an error must not erase its category.

    Configuration, validation and arbitrary RuntimeError failures are permanent.
    PostgreSQL connection failures, serialization conflicts and deadlocks may be
    retried because callers retain their transactional/idempotency safeguards.
    """
    seen = set()
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        if isinstance(error, (TimeoutError, ConnectionError)):
            return True
        if isinstance(error, DBAPIError) and error.connection_invalidated:
            return True
        state = getattr(error, 'sqlstate', None) or getattr(error, 'pgcode', None)
        if isinstance(state, str) and (state.startswith('08') or state in {'40001', '40P01'}):
            return True
        error = error.__cause__ or error.__context__
    return False
