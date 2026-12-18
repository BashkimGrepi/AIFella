from typing import Any

from app.main import create_app
from fastapi import FastAPI
from pytest import MonkeyPatch


def test_create_app_returns_fastapi_instance(settings_factory: Any):
    app = create_app(settings_factory())

    assert isinstance(app, FastAPI)


def test_application_metadata(settings_factory: Any):
    settings = settings_factory(
        app_name="Test Workspace",
        app_version="2.0.0",
        debug=True,
    )

    app = create_app(settings)

    assert app.title == "Test Workspace"
    assert app.version == "2.0.0"
    assert app.debug is True


def test_application_stores_settings(settings_factory: Any):
    settings = settings_factory()

    app = create_app(settings)

    assert app.state.settings is settings


def test_create_app_uses_default_settings(
    monkeypatch: MonkeyPatch,
    settings_factory: Any,
):
    settings = settings_factory()

    monkeypatch.setattr(
        "app.main.get_settings",
        lambda: settings,
    )

    app = create_app()

    assert app.state.settings is settings


def test_create_app_returns_independent_instances(
    settings_factory: Any,
):
    settings = settings_factory()

    first = create_app(settings)
    second = create_app(settings)

    assert first is not second
    assert first.state is not second.state


def test_applications_have_independent_configuration(
    settings_factory: Any,
):
    first = create_app(settings_factory(app_name="First Application"))

    second = create_app(settings_factory(app_name="Second Application"))

    assert first.title == "First Application"
    assert second.title == "Second Application"
