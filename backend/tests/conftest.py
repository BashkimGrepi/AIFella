from collections.abc import Callable
from typing import Any
from unittest.mock import AsyncMock

import pytest
from app.core.config import Settings, get_settings
from app.main import create_app
from fastapi.testclient import TestClient
from pytest import MonkeyPatch, fixture


@fixture(autouse=True)
def isolate_settings(monkeypatch: MonkeyPatch):
    for field_name in Settings.model_fields:
        monkeypatch.delenv(field_name.upper(), raising=False)
        monkeypatch.delenv(field_name.lower(), raising=False)

    get_settings.cache_clear()

    yield

    get_settings.cache_clear()


@fixture
def settings_factory() -> Callable[..., Settings]:
    def create_settings(**kwargs: Any) -> Settings:
        defaults: dict[str, Any] = {
            "database_url": (
                "postgresql+asyncpg://test_user:test_password@127.0.0.1:5433/aifela_test"
            ),
        }

        defaults.update(kwargs)

        return Settings(_env_file=None, **defaults)  # type: ignore

    return create_settings


@fixture
def isolated_cached_settings(
    monkeypatch: MonkeyPatch, settings_factory: Callable[..., Settings]
) -> Callable[..., Settings]:
    monkeypatch.setattr(
        "app.core.config.Settings",
        settings_factory,
    )

    return get_settings


@pytest.fixture
def app(settings_factory: Callable[..., Settings]):
    settings = settings_factory()
    return create_app(settings)


@pytest.fixture
def client(app):  # type: ignore
    with TestClient(app) as test_client:  # type: ignore
        yield test_client


@pytest.fixture(autouse=True)
def mock_database_connection(monkeypatch: Any):
    startup_check = AsyncMock(return_value=True)
    readiness_check = AsyncMock(return_value=True)

    monkeypatch.setattr(
        "app.core.lifespan.check_database_connection",
        startup_check,
    )

    monkeypatch.setattr(
        "app.api.v1.endpoints.system.check_database_connection",
        readiness_check,
    )

    return startup_check, readiness_check
