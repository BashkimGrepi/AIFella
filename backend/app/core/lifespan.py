import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import cast

from fastapi import FastAPI

from app.core.config import Settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    settings = cast(Settings, app.state.settings)

    logger.info(
        "Starting application: %s | Environment: %s",
        settings.app_name,
        settings.app_env,
    )

    app.state.is_ready = True
    try:
        yield
    finally:
        app.state.is_ready = False

        logger.info(
            "Shutting down application: %s",
            settings.app_name,
        )
