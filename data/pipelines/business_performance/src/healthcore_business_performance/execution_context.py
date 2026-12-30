"""Process-local correlation only; durable execution records remain in PostgreSQL."""
from contextvars import ContextVar

execution_id = ContextVar('business_execution_id', default=None)
execution_origin = ContextVar('business_execution_origin', default='API')
session_factory = ContextVar('business_execution_session_factory', default=None)
