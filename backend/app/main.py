from fastapi import FastAPI

from app.api.metadata import API_DESCRIPTION, API_TAGS
from app.api.middleware import register_middleware
from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.lifespan import lifespan


def create_app(settings: Settings | None = None) -> FastAPI:
    if settings is None:
        settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
        description=API_DESCRIPTION,
        openapi_tags=API_TAGS,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )
    application.include_router(api_router, prefix=settings.api_v1_prefix)

    register_middleware(application, settings)

    application.state.settings = settings
    application.state.is_ready = False

    application.state.engine = None
    application.state.session_factory = None

    return application


app = create_app()
