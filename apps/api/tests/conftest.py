import sys
import os
from pathlib import Path

os.environ.setdefault("AUTO_SEED", "false")
os.environ.setdefault("MONGO_URL", "disabled://")
os.environ.setdefault("POSTGRES_URL", "sqlite+pysqlite:///:memory:")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models.entities import Base


@pytest.fixture(autouse=True)
def sqlite_database(monkeypatch):
    from app.api.routes import calendar, questionnaire
    from app.db import postgres

    test_engine = create_engine("sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(test_engine)
    factory = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)

    def get_test_db():
        db = factory()
        try:
            yield db
        finally:
            db.close()

    monkeypatch.setattr(postgres, "SessionLocal", factory)
    monkeypatch.setattr(questionnaire, "get_db", get_test_db)
    monkeypatch.setattr(calendar, "get_db", get_test_db)
    yield
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()
