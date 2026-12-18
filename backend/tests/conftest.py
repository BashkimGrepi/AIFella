from typing import Any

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
def settings_factory() -> callable:
    def create_settings(**kwargs):
        return Settings(_env_file=None, **kwargs)

    return create_settings


@fixture
def isolated_cached_settings(monkeypatch: MonkeyPatch, settings_factory: callable) -> callable:
    monkeypatch.setattr(
        "app.core.config.Settings",
        settings_factory,
    )

    return get_settings


@pytest.fixture
def app(settings_factory: Any):
    settings = settings_factory()
    return create_app(settings)


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client
