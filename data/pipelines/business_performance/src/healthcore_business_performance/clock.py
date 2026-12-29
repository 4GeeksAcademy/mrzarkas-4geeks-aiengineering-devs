"""Server clock, overridden only by isolated synthetic QA; never an HTTP field."""
from datetime import UTC, datetime


def now():
    return datetime.now(UTC)
