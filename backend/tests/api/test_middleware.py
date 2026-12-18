from typing import Any

import pytest
from app.main import create_app
from fastapi.testclient import TestClient

ALLOWED_ORIGIN = "http://localhost:3000"
DISALLOWED_ORIGIN = "https://unknown.example"
HEALTH_PATH = "/api/v1/system/health"


@pytest.fixture
def cors_client(settings_factory: Any):
    settings = settings_factory(
        cors_origins=[ALLOWED_ORIGIN],
    )

    app = create_app(settings)

    with TestClient(app) as client:
        yield client


def test_allowed_origin_receives_cors_header(cors_client: TestClient):
    response = cors_client.get(
        HEALTH_PATH,
        headers={"Origin": ALLOWED_ORIGIN},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ALLOWED_ORIGIN


def test_disallowed_origin_receives_no_cors_header(cors_client: TestClient):
    response = cors_client.get(
        HEALTH_PATH,
        headers={"Origin": DISALLOWED_ORIGIN},
    )

    assert "access-control-allow-origin" not in response.headers


def test_request_without_origin_succeeds(cors_client: TestClient):
    response = cors_client.get(HEALTH_PATH)

    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers


def test_allowed_preflight_request(cors_client: TestClient):
    response = cors_client.options(
        HEALTH_PATH,
        headers={
            "Origin": ALLOWED_ORIGIN,
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ALLOWED_ORIGIN


def test_disallowed_preflight_origin(cors_client: TestClient):
    response = cors_client.options(
        HEALTH_PATH,
        headers={
            "Origin": DISALLOWED_ORIGIN,
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


@pytest.mark.parametrize(
    "method",
    ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
)
def test_allowed_preflight_methods(cors_client: TestClient, method: str):
    response = cors_client.options(
        HEALTH_PATH,
        headers={
            "Origin": ALLOWED_ORIGIN,
            "Access-Control-Request-Method": method,
        },
    )

    assert response.status_code == 200


def test_disallowed_preflight_method(cors_client: TestClient):
    response = cors_client.options(
        HEALTH_PATH,
        headers={
            "Origin": ALLOWED_ORIGIN,
            "Access-Control-Request-Method": "TRACE",
        },
    )

    assert response.status_code == 400


def test_allowed_preflight_headers(cors_client: TestClient):
    response = cors_client.options(
        HEALTH_PATH,
        headers={
            "Origin": ALLOWED_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": ("Authorization, Content-Type"),
        },
    )

    assert response.status_code == 200


def test_disallowed_preflight_header(cors_client: TestClient):
    response = cors_client.options(
        HEALTH_PATH,
        headers={
            "Origin": ALLOWED_ORIGIN,
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "X-Unknown-Header",
        },
    )

    assert response.status_code == 400


def test_credentials_are_not_allowed(cors_client: TestClient):
    response = cors_client.get(
        HEALTH_PATH,
        headers={"Origin": ALLOWED_ORIGIN},
    )

    assert "access-control-allow-credentials" not in response.headers


def test_preflight_max_age(cors_client: TestClient):
    response = cors_client.options(
        HEALTH_PATH,
        headers={
            "Origin": ALLOWED_ORIGIN,
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.headers["access-control-max-age"] == "600"


def test_empty_allowed_origins(settings_factory: Any):
    app = create_app(settings_factory(cors_origins=[]))

    with TestClient(app) as client:
        response = client.get(
            HEALTH_PATH,
            headers={"Origin": ALLOWED_ORIGIN},
        )

    assert "access-control-allow-origin" not in response.headers


def test_multiple_allowed_origins(settings_factory: Any):
    origins = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]

    app = create_app(settings_factory(cors_origins=origins))

    with TestClient(app) as client:
        for origin in origins:
            response = client.get(
                HEALTH_PATH,
                headers={"Origin": origin},
            )

            assert response.status_code == 200
            assert response.headers["access-control-allow-origin"] == origin
