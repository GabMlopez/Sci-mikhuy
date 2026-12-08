from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.postgres_url,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False} if settings.postgres_url.startswith("sqlite") else {},
    poolclass=StaticPool if settings.postgres_url.startswith("sqlite") else None,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
