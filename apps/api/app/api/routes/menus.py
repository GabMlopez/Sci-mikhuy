from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo.errors import PyMongoError
from sqlalchemy.orm import Session

from app.db.mongo import get_catalog
from app.db.postgres import get_db
from app.db.redis import get_redis_client
from app.services.menus import list_menus

router = APIRouter(prefix="/api/menus", tags=["menus"])


@router.get("")
def get_menus(
    filter: Literal["preferred", "caloric", "healthy"],
    ingredient: str | None = Query(default=None, max_length=80),
    session_id: str | None = None,
    limit: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return list_menus(get_catalog(), get_redis_client(), filter, ingredient, session_id, limit, db)
    except PyMongoError as exc:
        raise HTTPException(status_code=503, detail="El catálogo de platos no está disponible temporalmente.") from exc
