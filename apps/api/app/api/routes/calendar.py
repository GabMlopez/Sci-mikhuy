from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.postgres import get_db
from app.models.entities import SessionRecord

router = APIRouter(prefix="/api/calendar", tags=["calendar"])


@router.get("")
def get_calendar(session_id: UUID, db: Session = Depends(get_db)) -> dict:
    if db.get(SessionRecord, session_id) is None:
        raise HTTPException(status_code=404, detail="La sesión no existe o ya no está disponible.")
    return {"session_id": str(session_id), "meals": []}
