from uuid import UUID

from fastapi import Depends, HTTPException

from app.auth.dependencies import Actor, require_capability
from app.auth.roles import RESPONSIBLE_AREA

# Existing synthetic reference-data ID for key patientAccess, not a new role.
PATIENT_ACCESS_AREA_ID = UUID("00000000-0000-0000-0000-000000000203")


async def knowledge_actor(actor: Actor = Depends(require_capability("knowledge:query"))) -> Actor:
    if actor.role == RESPONSIBLE_AREA and actor.area_id != PATIENT_ACCESS_AREA_ID:
        raise HTTPException(403, "Knowledge access is restricted to Patient Access")
    return actor
