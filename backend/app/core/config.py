from enum import StrEnum
from functools import lru_cache
from pathlib import Path
from typing import Self

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIR / ".env"


class Environment(StrEnum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TESTING = "testing"


class LogLevel(StrEnum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class Settings(BaseSettings):
    app_name: str = Field(min_length=1, default="My App")
    app_version: str = Field(min_length=1, default="1.0.0")
    app_env: Environment = Environment.DEVELOPMENT

    debug: bool = False

    database_url: SecretStr
    db_pool_size: int = Field(default=5, ge=1)
    db_max_overflow: int = Field(default=5, ge=0)
    db_pool_timeout: int = Field(default=30, ge=1)
    db_pool_recycle: int = Field(default=1800, ge=1)
    db_pool_pre_ping: bool = Field(default=True)
    db_echo: bool = Field(default=False)

    api_host: str = Field(min_length=1, default="127.0.0.1")
    api_port: int = Field(default=8000, ge=1, le=65535)
    api_v1_prefix: str = "/api/v1"

    log_level: LogLevel = LogLevel.INFO

    cors_origins: list[str] = Field(default_factory=list)

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
        hide_input_in_errors=True,
    )

    @field_validator("app_name", "app_version", "api_host")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Value cannot be empty")

        return value

    @field_validator("api_v1_prefix")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        if not value.startswith("/"):
            raise ValueError("API prefix must start with '/'")

        if value.endswith("/"):
            raise ValueError("API prefix must not end with '/'")

        return value

    @model_validator(mode="after")
    def validate_production_settings(self) -> Self:
        if self.app_env == Environment.PRODUCTION:
            if self.debug:
                raise ValueError("Debug mode cannot be enabled in production")

            if "*" in self.cors_origins:
                raise ValueError("Wildcard '*' is not allowed in CORS origins for production")

        return self

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: SecretStr) -> SecretStr:
        raw_url = value.get_secret_value()

        if not raw_url.strip():
            raise ValueError("Database URL cannot be empty")

        try:
            url = make_url(raw_url)
        except (ArgumentError, ValueError):
            raise ValueError("Invalid database URL") from None

        if url.drivername != "postgresql+asyncpg":
            raise ValueError("Database URL must use the 'postgresql+asyncpg' driver")

        if not url.username:
            raise ValueError("Database URL must include a username")

        if not url.password:
            raise ValueError("Database URL must include a password")

        if not url.database:
            raise ValueError("Database URL must include a database name")

        if url.port is not None and not 1 <= url.port <= 65535:
            raise ValueError("Database URL must include a valid port number between 1 and 65535")

        if not url.host:
            raise ValueError("Database URL must include a host")

        return value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # pyright: ignore[reportCallIssue]
