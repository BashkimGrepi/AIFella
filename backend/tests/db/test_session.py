from unittest.mock import MagicMock

import pytest
import pytest_asyncio
from app.db.engine import create_database_engine
from app.db.session import create_session_factory
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
)


@pytest_asyncio.fixture  # type: ignore
async def database_engine(settings_factory):  # type: ignore
    engine = create_database_engine(settings_factory())  # type: ignore

    try:
        yield engine
    finally:
        await engine.dispose()


@pytest.fixture
def session_factory(database_engine):  # type: ignore
    return create_session_factory(database_engine)  # type: ignore


def test_create_session_factory(session_factory):  # type: ignore
    assert isinstance(session_factory, async_sessionmaker)


def test_session_factory_uses_correct_engine(
    session_factory,  # type: ignore
    database_engine,  # type: ignore
):
    assert session_factory.kw["bind"] is database_engine  # type: ignore


def test_session_factory_uses_async_session(session_factory):  # type: ignore
    assert session_factory.class_ is AsyncSession  # type: ignore


def test_session_factory_disables_expire_on_commit(
    session_factory,  # type: ignore
):
    assert session_factory.kw["expire_on_commit"] is False  # type: ignore


def test_session_factory_disables_autoflush(session_factory):  # type: ignore
    assert session_factory.kw["autoflush"] is False  # type: ignore


def test_session_factory_enables_autobegin(session_factory):  # type: ignore
    assert session_factory.kw["autobegin"] is True  # type: ignore


@pytest.mark.asyncio
async def test_factory_creates_async_session(session_factory):  # type: ignore
    async with session_factory() as session:  # type: ignore
        assert isinstance(session, AsyncSession)  # type: ignore


@pytest.mark.asyncio
async def test_session_uses_correct_engine(
    session_factory,  # type: ignore
    database_engine,  # type: ignore
):
    async with session_factory() as session:  # type: ignore
        assert session.bind is database_engine  # type: ignore


@pytest.mark.asyncio
async def test_sessions_are_independent(session_factory):  # type: ignore
    async with (
        session_factory() as first,  # type: ignore
        session_factory() as second,  # type: ignore
    ):
        assert first is not second  # type: ignore
        assert first.sync_session is not second.sync_session  # type: ignore


@pytest.mark.asyncio
async def test_sessions_share_same_engine(
    session_factory,  # type: ignore
    database_engine,  # type: ignore
):
    async with (
        session_factory() as first,  # type: ignore
        session_factory() as second,  # type: ignore
    ):
        assert first.bind is second.bind  # type: ignore
        assert first.bind is database_engine  # type: ignore


@pytest.mark.asyncio
async def test_session_creation_does_not_open_connection(
    session_factory,  # type: ignore
    database_engine,  # type: ignore
):
    async with session_factory():  # type: ignore
        assert database_engine.pool.checkedout() == 0  # type: ignore
        assert database_engine.pool.checkedin() == 0  # type: ignore


@pytest.mark.asyncio
async def test_new_session_has_no_active_transaction(
    session_factory,  # type: ignore
):
    async with session_factory() as session:  # type: ignore
        assert session.in_transaction() is False  # type: ignore


@pytest.mark.asyncio
async def test_session_autoflush_is_disabled(session_factory):  # type: ignore
    async with session_factory() as session:  # type: ignore
        assert session.autoflush is False  # type: ignore


@pytest.mark.asyncio
async def test_session_expire_on_commit_is_disabled(
    session_factory,  # type: ignore
):
    async with session_factory() as session:  # type: ignore
        assert session.sync_session.expire_on_commit is False  # type: ignore


@pytest.mark.asyncio
async def test_session_factories_are_independent(database_engine):  # type: ignore
    first = create_session_factory(database_engine)  # type: ignore
    second = create_session_factory(database_engine)  # type: ignore

    assert first is not second  # type: ignore


def test_factory_passes_correct_configuration(
    monkeypatch,  # type: ignore
    database_engine,  # type: ignore
):
    factory = MagicMock()  # type: ignore

    monkeypatch.setattr(  # type: ignore
        "app.db.session.async_sessionmaker",
        factory,
    )

    result = create_session_factory(database_engine)  # type: ignore

    factory.assert_called_once_with(
        bind=database_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autobegin=True,
    )

    assert result is factory.return_value
