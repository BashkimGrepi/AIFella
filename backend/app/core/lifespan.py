import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import cast

from fastapi import FastAPI

from app.core.config import Settings
from app.db.engine import (
    check_database_connection,
    create_database_engine,
    dispose_database_engine,
)
from app.db.session import create_session_factory

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    settings = cast(Settings, app.state.settings)

    logger.info(
        "Starting application: %s | Environment: %s",
        settings.app_name,
        settings.app_env,
    )

    app.state.is_ready = False
    engine = create_database_engine(settings)

    try:
        app.state.engine = engine
        app.state.session_factory = create_session_factory(engine)

        if not await check_database_connection(engine):
            raise RuntimeError("Database connection failed")

        app.state.is_ready = True
        yield

    finally:
        app.state.is_ready = False
        app.state.session_factory = None
        app.state.engine = None

        logger.info(
            "Shutting down application: %s",
            settings.app_name,
        )
        await dispose_database_engine(engine)
