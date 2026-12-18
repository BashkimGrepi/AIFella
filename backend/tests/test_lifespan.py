from typing import Any

from app.main import create_app
from fastapi.testclient import TestClient


def test_application_is_not_ready_before_startup(settings_factory: Any):
    app = create_app(settings_factory())

    assert app.state.is_ready is False


def test_application_is_ready_during_lifespan(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app):
        assert app.state.is_ready is True


def test_application_is_not_ready_after_shutdown(settings_factory: Any):
    app = create_app(settings_factory())

    with TestClient(app):
        assert app.state.is_ready is True

    assert app.state.is_ready is False


def test_lifespan_preserves_application_settings(settings_factory: Any):
    settings = settings_factory()
    app = create_app(settings)

    with TestClient(app):
        assert app.state.settings is settings

    assert app.state.settings is settings


def test_application_instances_have_independent_lifecycles(
    settings_factory: Any,
):
    first = create_app(settings_factory())
    second = create_app(settings_factory())

    with TestClient(first):
        assert first.state.is_ready is True
        assert second.state.is_ready is False

        with TestClient(second):
            assert first.state.is_ready is True
            assert second.state.is_ready is True

        assert first.state.is_ready is True
        assert second.state.is_ready is False

    assert first.state.is_ready is False
    assert second.state.is_ready is False
