from typing import Any

from app.main import create_app
from fastapi.testclient import TestClient


def test_health_returns_200(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app) as client:
        response = client.get("/api/v1/system/health")

    assert response.status_code == 200


def test_health_response_schema(settings_factory: Any):
    app = create_app(settings_factory(app_version="0.1.0"))

    with TestClient(app) as client:
        response = client.get("/api/v1/system/health")

    assert response.json() == {
        "status": "healthy",
        "version": "0.1.0",
    }


def test_health_uses_application_version(settings_factory: Any):
    settings = settings_factory(app_version="2.5.0")
    app = create_app(settings)

    with TestClient(app) as client:
        response = client.get("/api/v1/system/health")

    assert response.json()["version"] == "2.5.0"


def test_readiness_returns_200(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app) as client:
        response = client.get("/api/v1/system/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_readiness_returns_503_when_not_ready(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app) as client:
        app.state.is_ready = False

        response = client.get("/api/v1/system/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "not_ready"}


def test_health_is_independent_of_readiness(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app) as client:
        app.state.is_ready = False

        health = client.get("/api/v1/system/health")
        readiness = client.get("/api/v1/system/ready")

    assert health.status_code == 200
    assert readiness.status_code == 503


def test_readiness_recovers(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app) as client:
        app.state.is_ready = False
        unavailable = client.get("/api/v1/system/ready")

        app.state.is_ready = True
        available = client.get("/api/v1/system/ready")

    assert unavailable.status_code == 503
    assert available.status_code == 200


def test_system_endpoints_exist_in_openapi(settings_factory: Any):
    app = create_app(settings_factory())

    paths = app.openapi()["paths"]

    assert "/api/v1/system/health" in paths
    assert "/api/v1/system/ready" in paths


def test_readiness_documents_503_response(settings_factory: Any):
    app = create_app(settings_factory())

    responses = app.openapi()["paths"]["/api/v1/system/ready"]["get"]["responses"]

    assert "200" in responses
    assert "503" in responses


def test_system_endpoints_use_custom_prefix(settings_factory: Any):
    app = create_app(settings_factory(api_v1_prefix="/api/v2"))

    with TestClient(app) as client:
        health = client.get("/api/v2/system/health")
        readiness = client.get("/api/v2/system/ready")

    assert health.status_code == 200
    assert readiness.status_code == 200
