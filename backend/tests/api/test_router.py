from typing import Any

from app.main import create_app
from fastapi.testclient import TestClient


def test_system_ping_returns_200(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app) as client:
        response = client.get("/api/v1/system/ping")

    assert response.status_code == 200


def test_system_ping_response(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app) as client:
        response = client.get("/api/v1/system/ping")

    assert response.json() == {"message": "pong"}


def test_unversioned_endpoint_returns_404(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app) as client:
        response = client.get("/system/ping")

    assert response.status_code == 404


def test_custom_api_prefix(settings_factory: Any):
    settings = settings_factory(api_v1_prefix="/api/v2")
    app = create_app(settings)

    with TestClient(app) as client:
        response = client.get("/api/v2/system/ping")

    assert response.status_code == 200
    assert response.json() == {"message": "pong"}


def test_default_prefix_is_not_registered_with_custom_prefix(
    settings_factory: Any,
):
    settings = settings_factory(api_v1_prefix="/api/v2")
    app = create_app(settings)

    with TestClient(app) as client:
        response = client.get("/api/v1/system/ping")

    assert response.status_code == 404


def test_system_endpoint_exists_in_openapi(settings_factory: Any):
    app = create_app(settings_factory())

    schema = app.openapi()

    assert "/api/v1/system/ping" in schema["paths"]
    assert "get" in schema["paths"]["/api/v1/system/ping"]


def test_system_endpoint_has_correct_tag(settings_factory: Any):
    app = create_app(settings_factory())

    schema = app.openapi()
    endpoint = schema["paths"]["/api/v1/system/ping"]["get"]

    assert endpoint["tags"] == ["System"]


def test_system_ping_rejects_post_method(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app) as client:
        response = client.post("/api/v1/system/ping")

    assert response.status_code == 405
