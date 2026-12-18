from fastapi import APIRouter, Request, Response, status

from app.api.dependencies import SettingsDep
from app.api.v1.schemas.system import HealthResponse, ReadinessResponse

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
def get_readiness(request: Request, response: Response) -> ReadinessResponse:
    if not request.app.state.is_ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return ReadinessResponse(status="not_ready")
    return ReadinessResponse(status="ready")
