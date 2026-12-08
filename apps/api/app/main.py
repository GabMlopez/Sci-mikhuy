from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.health import router as health_router
from app.api.routes.analyze import router as analyze_router
from app.api.routes.calendar import router as calendar_router
from app.api.routes.menus import router as menus_router
from app.api.routes.questionnaire import router as questionnaire_router
from app.core.config import settings
from app.db.mongo import get_catalog
from app.db.redis import get_redis_client


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.auto_seed and settings.mongo_url != "disabled://":
        try:
            from app.db.seed import seed_catalog

            seed_catalog(get_catalog())
        except Exception:
            # Catalog endpoints will surface a clear availability error. API
            # startup stays available for health and questionnaire workflows.
            import logging

            logging.getLogger(__name__).warning("Mongo catalog seed could not run during startup", exc_info=True)
    yield


app = FastAPI(title="Scy Mikhuy MVP API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.include_router(health_router)
app.include_router(questionnaire_router)
app.include_router(menus_router)
app.include_router(calendar_router)
app.include_router(analyze_router)
