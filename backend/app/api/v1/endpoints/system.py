from typing import cast

from fastapi import APIRouter, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncEngine

from app.api.dependencies import SettingsDep
from app.api.v1.schemas.system import HealthResponse, ReadinessResponse
from app.db.engine import check_database_connection

router = APIRouter(
    prefix="/system",
    tags=["System"],
)


@router.get(
    "/ping",
    summary="Ping the API",
    description="Endpoint to check if the API is responsive",
    response_description="Response indicating the API is responsive",
)
def ping():
    return {"message": "pong"}


@router.get("/health", response_model=HealthResponse)
def get_health(settings: SettingsDep) -> HealthResponse:
    return HealthResponse(status="healthy", version=settings.app_version)


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    responses={503: {"model": ReadinessResponse, "description": "Application is not ready"}},
)
async def get_readiness(request: Request, response: Response) -> ReadinessResponse:
    is_ready = request.app.state.is_ready

    engine: AsyncEngine | None = cast(
        AsyncEngine | None, getattr(request.app.state, "engine", None)
    )

    if not is_ready or engine is None:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return ReadinessResponse(status="not_ready")

    if not await check_database_connection(engine):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return ReadinessResponse(status="not_ready")
    return ReadinessResponse(status="ready")
