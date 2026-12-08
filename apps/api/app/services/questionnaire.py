from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.entities import QuestionnaireRecord, SessionRecord
from app.schemas.questionnaire import QuestionnaireInput
from app.services.calories import calculate_kcal_target


def create_questionnaire(db: Session, payload: QuestionnaireInput) -> tuple[SessionRecord, QuestionnaireRecord]:
    session = SessionRecord(id=uuid4())
    target = calculate_kcal_target(
        age=payload.child_age,
        weight_kg=payload.child_weight_kg,
        height_cm=payload.child_height_cm,
        sex=payload.sex_for_equation,
        activity_level=payload.activity_level,
    )
    questionnaire = QuestionnaireRecord(
        id=uuid4(),
        session_id=session.id,
        eating_habits=payload.eating_habits,
        preferred_foods=payload.preferred_foods,
        child_name=payload.child_name.strip(),
        child_age=payload.child_age,
        child_weight_kg=payload.child_weight_kg,
        child_height_cm=payload.child_height_cm,
        sex_for_equation=payload.sex_for_equation,
        activity_level=payload.activity_level,
        consent_accepted_at=datetime.now(timezone.utc),
        kcal_target=target,
    )
    db.add(session)
    db.flush()
    db.add(questionnaire)
    db.commit()
    db.refresh(session)
    db.refresh(questionnaire)
    return session, questionnaire
