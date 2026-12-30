"""Bound source reads inside the existing read-only repeatable-read transaction."""
import os
from contextlib import asynccontextmanager

from sqlalchemy import func, select
from sqlalchemy.sql import Select


class SourceReadLimitExceeded(ValueError):
    def __init__(self):
        super().__init__('SOURCE_READ_LIMIT_EXCEEDED')


class BoundedSession:
    def __init__(self, session, limit):
        self.session, self.limit = session, limit

    def __getattr__(self, name):
        return getattr(self.session, name)

    async def check(self, statement):
        if isinstance(statement, Select):
            # Count at most limit+1 rows without hydrating source objects. The
            # actual source query runs in THIS same RR snapshot afterwards.
            query = statement.order_by(None).limit(self.limit+1).subquery()
            count = await self.session.scalar(select(func.count()).select_from(query))
            if count > self.limit:
                raise SourceReadLimitExceeded()

    async def execute(self, statement, *args, **kwargs):
        await self.check(statement)
        return await self.session.execute(statement, *args, **kwargs)

    async def scalar(self, statement, *args, **kwargs):
        await self.check(statement)
        return await self.session.scalar(statement, *args, **kwargs)

    async def scalars(self, statement, *args, **kwargs):
        await self.check(statement)
        return await self.session.scalars(statement, *args, **kwargs)


def bounded_factory(factory):
    try:
        limit = int(os.environ.get('BPP_MAX_SOURCE_ROWS', '100000'))
        if limit < 1:
            raise ValueError()
    except ValueError:
        raise ValueError('SOURCE_READ_LIMIT_INVALID') from None

    @asynccontextmanager
    async def session():
        async with factory() as original:
            yield BoundedSession(original, limit)
    return session
