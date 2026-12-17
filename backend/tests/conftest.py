import pytest
from app.core.config import Settings, get_settings


@pytest.fixture(autouse=True)
def isolate_settings(monkeypatch):
    for field_name in Settings.model_fields:
        monkeypatch.delenv(field_name.upper(), raising=False)
        monkeypatch.delenv(field_name.lower(), raising=False)

    get_settings.cache_clear()

    yield

    get_settings.cache_clear()


@pytest.fixture
def settings_factory():
    def create_settings(**kwargs):
        return Settings(_env_file=None, **kwargs)

    return create_settings


@pytest.fixture
def isolated_cached_settings(monkeypatch, settings_factory):
    monkeypatch.setattr(
        "app.core.config.Settings",
        settings_factory,
    )

    return get_settings
