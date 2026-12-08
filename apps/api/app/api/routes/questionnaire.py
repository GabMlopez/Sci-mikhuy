from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.postgres import get_db
from app.schemas.questionnaire import QuestionnaireCreated, QuestionnaireInput
from app.services.questionnaire import create_questionnaire

router = APIRouter(prefix="/api/questionnaire", tags=["questionnaire"])


@router.post("", response_model=QuestionnaireCreated, status_code=201)
def submit_questionnaire(payload: QuestionnaireInput, db: Session = Depends(get_db)) -> QuestionnaireCreated:
    session, questionnaire = create_questionnaire(db, payload)
    return QuestionnaireCreated(
        session_id=str(session.id),
        kcal_target=questionnaire.kcal_target,
        created_at=session.created_at.isoformat(),
    )
