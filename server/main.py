"""Application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from server.api import health
from server.config import DatabaseSettings, Environment, Settings
from server.db import build_engine
from server.errors import install_error_handlers
from server.middleware import DOCS_PATH, BodyLimitMiddleware, RequestContextMiddleware
from server.web import install_web


def create_app(settings: Settings, database: DatabaseSettings) -> FastAPI:
    engine = build_engine(database)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        yield
        engine.dispose()

    app = FastAPI(
        title="English AI",
        lifespan=lifespan,
        openapi_url="/api/openapi.json" if settings.docs_enabled else None,
        docs_url=DOCS_PATH if settings.docs_enabled else None,
        redoc_url=None,
    )
    app.state.engine = engine

    # The last one added runs first.
    app.add_middleware(BodyLimitMiddleware)
    app.add_middleware(
        RequestContextMiddleware,
        hsts=settings.environment is Environment.PRODUCTION,
        docs_enabled=settings.docs_enabled,
    )
    install_error_handlers(app)
    app.include_router(health.router)
    install_web(app, settings.web_dist)  # Catches every other path, so it must come last.
    return app
