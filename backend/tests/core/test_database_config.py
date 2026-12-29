from typing import Any

import pytest
from pydantic import SecretStr, ValidationError

VALID_DATABASE_URL = "postgresql+asyncpg://test_user:test_password@localhost:5432/test_db"


def test_database_url_is_secret(settings_factory: Any):
    settings = settings_factory(
        database_url=VALID_DATABASE_URL,
    )

    assert isinstance(settings.database_url, SecretStr)


def test_valid_database_url(settings_factory: Any):
    settings = settings_factory(
        database_url=VALID_DATABASE_URL,
    )

    assert settings.database_url.get_secret_value() == VALID_DATABASE_URL


@pytest.mark.parametrize(
    "database_url",
    [
        "",
        " ",
        "invalid-url",
        "sqlite:///database.db",
        "postgresql://user:password@localhost/db",
        "postgresql+psycopg://user:password@localhost/db",
        "postgresql+asyncpg://localhost/db",
        "postgresql+asyncpg://user@localhost/db",
        "postgresql+asyncpg://user:password@/db",  # Missing host
        "postgresql+asyncpg://user:password@localhost",  # Missing database
        "postgresql+asyncpg://user:password@localhost:0/db",  # Invalid port
        "postgresql+asyncpg://user:password@localhost:65536/db",  # Invalid port
        "postgresql+asyncpg://user:password@localhost:abc/db",  # Invalid port
    ],
)
def test_invalid_database_url(
    settings_factory: Any,
    database_url: str,
):
    with pytest.raises(ValidationError):
        settings_factory(database_url=database_url)


def test_database_url_without_explicit_port(settings_factory: Any):
    database_url = "postgresql+asyncpg://user:password@localhost/database"

    settings = settings_factory(database_url=database_url)

    assert settings.database_url.get_secret_value() == database_url


def test_database_pool_defaults(settings_factory: Any):
    settings = settings_factory()

    assert settings.db_pool_size == 5
    assert settings.db_max_overflow == 5
    assert settings.db_pool_timeout == 30
    assert settings.db_pool_recycle == 1800
    assert settings.db_pool_pre_ping is True
    assert settings.db_echo is False


def test_custom_database_pool_configuration(settings_factory: Any):
    settings = settings_factory(
        db_pool_size=10,
        db_max_overflow=15,
        db_pool_timeout=60,
        db_pool_recycle=3600,
        db_pool_pre_ping=False,
        db_echo=True,
    )

    assert settings.db_pool_size == 10
    assert settings.db_max_overflow == 15
    assert settings.db_pool_timeout == 60
    assert settings.db_pool_recycle == 3600
    assert settings.db_pool_pre_ping is False
    assert settings.db_echo is True


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("db_pool_size", 0),
        ("db_pool_size", -1),
        ("db_max_overflow", -1),
        ("db_pool_timeout", 0),
        ("db_pool_timeout", -1),
        ("db_pool_recycle", 0),
        ("db_pool_recycle", -1),
    ],
)
def test_invalid_database_pool_configuration(
    settings_factory: Any,
    field: str,
    value: Any,
):
    with pytest.raises(ValidationError):
        settings_factory(**{field: value})


def test_zero_max_overflow_is_allowed(settings_factory: Any):
    settings = settings_factory(db_max_overflow=0)

    assert settings.db_max_overflow == 0


def test_database_password_is_masked(settings_factory: Any):
    settings = settings_factory(
        database_url=VALID_DATABASE_URL,
    )

    assert "test_password" not in repr(settings)
    assert "test_password" not in str(settings.database_url)


def test_database_configuration_from_environment(
    monkeypatch: Any,
    settings_factory: Any,
):
    monkeypatch.setenv("DB_POOL_SIZE", "8")
    monkeypatch.setenv("DB_MAX_OVERFLOW", "12")
    monkeypatch.setenv("DB_POOL_TIMEOUT", "45")
    monkeypatch.setenv("DB_POOL_RECYCLE", "900")
    monkeypatch.setenv("DB_POOL_PRE_PING", "false")
    monkeypatch.setenv("DB_ECHO", "true")

    settings = settings_factory()

    assert settings.db_pool_size == 8
    assert settings.db_max_overflow == 12
    assert settings.db_pool_timeout == 45
    assert settings.db_pool_recycle == 900
    assert settings.db_pool_pre_ping is False
    assert settings.db_echo is True
