from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core import cache, database
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.logging import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    await database.connect()
    await cache.connect()
    yield
    await cache.close()
    await database.close()


def create_app() -> FastAPI:
    s = get_settings()
    app = FastAPI(title=s.app_name, lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=s.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        return JSONResponse(
            {"error": exc.code, "detail": exc.message},
            status_code=exc.status,
        )

    @app.get("/health", tags=["health"])
    async def health():
        return {"status": "ok", "service": s.app_name}

    @app.get("/ready", tags=["health"])
    async def ready():
        try:
            await database.get_db().command("ping")
            await cache.get_cache().ping()
        except Exception as exc:
            print("READINESS ERROR:", repr(exc))
            return JSONResponse({"status": "not_ready"}, status_code=503)

        return {"status": "ready"}

    app.include_router(api_router, prefix="/api/v1")
    return app


app = create_app()
