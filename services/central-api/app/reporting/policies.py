"""Reporting-only synthetic role policy using existing signed jurisdiction claims."""
from fastapi import Depends, HTTPException
from sqlalchemy import select

from app.auth.dependencies import get_current_actor
from app.db import session as database
from app.reference_data.models import Jurisdiction

ROLES = {'read':{'direction','compliance'},'status':{'direction','compliance','technology','admin'},
         'run':{'technology','admin'}}


def factory():
    if database.SessionLocal is None:raise HTTPException(503,'Reporting unavailable')
    return database.SessionLocal


def require(action):
    async def authorize(actor=Depends(get_current_actor)):
        if actor.role not in ROLES[action] or not actor.jurisdiction_ids:
            raise HTTPException(403,'Reporting access denied')
        try:
            async with factory()() as session:
                countries=frozenset((await session.scalars(select(Jurisdiction.key).where(
                    Jurisdiction.id.in_(actor.jurisdiction_ids),Jurisdiction.is_active.is_(True),
                    Jurisdiction.key.in_(('US','UK'))))).all())
        except HTTPException:raise
        except Exception:raise HTTPException(503,'Reporting unavailable') from None
        if not countries or action=='read' and countries!=frozenset(('US','UK')):
            raise HTTPException(403,'Reporting access denied')
        return actor,countries
    return authorize
