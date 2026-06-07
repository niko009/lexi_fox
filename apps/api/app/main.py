from fastapi import FastAPI

from app.core.config import get_settings
from app.core.db import ping_database
from app.modules.ai import router as ai_router
from app.modules.auth import router as auth_router
from app.modules.goals import router as goals_router
from app.modules.lessons import router as lessons_router
from app.modules.profiles import router as profiles_router
from app.modules.progress import router as achievements_router
from app.modules.progress import summary_router as progress_router
from app.modules.speech import router as speech_router
from app.modules.speech.speaking_router import router as speaking_router
from app.modules.vocabulary import router as vocabulary_router


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    @app.get("/health", tags=["health"])
    async def healthcheck() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/health", tags=["health"])
    async def api_healthcheck() -> dict[str, str]:
        ping_database()
        return {"status": "ok", "service": settings.app_name, "database": "ok"}

    app.include_router(ai_router)
    app.include_router(achievements_router)
    app.include_router(auth_router)
    app.include_router(goals_router)
    app.include_router(lessons_router)
    app.include_router(profiles_router)
    app.include_router(progress_router)
    app.include_router(speech_router)
    app.include_router(speaking_router)
    app.include_router(vocabulary_router)

    return app


app = create_app()
