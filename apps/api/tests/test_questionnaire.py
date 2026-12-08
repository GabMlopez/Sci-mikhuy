from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import UUID

from fastapi.testclient import TestClient

from app.api.routes.questionnaire import get_db
from app.main import app
from app.services.calories import calculate_kcal_target

PAYLOAD = {
    "eating_habits": {"notes": ["desayuno en familia"]},
    "preferred_foods": ["quinua", "tomate"],
    "child_name": "Sam",
    "child_age": 8,
    "child_weight_kg": 28,
    "child_height_cm": 128,
    "sex_for_equation": "female",
    "activity_level": "moderate",
    "consent_accepted": True,
}


class FakeDb:
    def __init__(self) -> None:
        self.records = []

    def add(self, record) -> None:
        self.records.append(record)

    def flush(self) -> None:
        return None

    def commit(self) -> None:
        for record in self.records:
            if hasattr(record, "created_at"):
                record.created_at = datetime.now(timezone.utc)

    def refresh(self, record) -> None:
        return None

    def close(self) -> None:
        return None


def test_questionnaire_requires_consent_before_persisting() -> None:
    fake_db = FakeDb()
    app.dependency_overrides[get_db] = lambda: fake_db
    try:
        with TestClient(app) as client:
            payload = {**PAYLOAD, "consent_accepted": False}
            response = client.post("/api/questionnaire", json=payload)
        assert response.status_code == 422
        assert fake_db.records == []
    finally:
        app.dependency_overrides.clear()


def test_questionnaire_persists_session_and_returns_calorie_estimate() -> None:
    fake_db = FakeDb()
    app.dependency_overrides[get_db] = lambda: fake_db
    try:
        with TestClient(app) as client:
            response = client.post("/api/questionnaire", json=PAYLOAD)
        assert response.status_code == 201
        body = response.json()
        assert UUID(body["session_id"])
        assert body["kcal_target_is_estimate"] is True
        assert body["kcal_target"] == calculate_kcal_target(8, 28, 128, "female", "moderate")
        assert len(fake_db.records) == 2
        questionnaire = next(record for record in fake_db.records if hasattr(record, "consent_accepted_at"))
        assert questionnaire.consent_accepted_at.tzinfo is not None
    finally:
        app.dependency_overrides.clear()
