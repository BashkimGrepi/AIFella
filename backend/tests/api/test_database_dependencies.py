from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from app.api.dependencies import (
    SessionDep,
    get_db_session,
    get_session_factory,
)
from app.db.engine import create_database_engine
from app.db.session import create_session_factory
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession


@pytest_asyncio.fixture
async def database_engine(settings_factory: Any):
    engine = create_database_engine(settings_factory())

    try:
        yield engine
    finally:
        await engine.dispose()


@pytest.fixture
def database_app(database_engine: Any):
    app = FastAPI()

    app.state.session_factory = create_session_factory(database_engine)

    return app


@pytest.fixture
def database_request(database_app: FastAPI):
    return Request(
        {
            "type": "http",
            "app": database_app,
        }
    )


@pytest.fixture
def mocked_session_factory(database_app: FastAPI):
    session = AsyncMock(spec=AsyncSession)

    context_manager = MagicMock()
    context_manager.__aenter__ = AsyncMock(
        return_value=session,
    )
    context_manager.__aexit__ = AsyncMock(
        return_value=False,
    )

    factory = MagicMock(return_value=context_manager)

    database_app.state.session_factory = factory

    return factory, session, context_manager


def test_get_session_factory(
    database_app: FastAPI,
    database_request: Request,
):
    factory = get_session_factory(database_request)

    assert factory is database_app.state.session_factory


def test_missing_session_factory_raises_error():
    app = FastAPI()

    request = Request(
        {
            "type": "http",
            "app": app,
        }
    )

    with pytest.raises(
        RuntimeError,
        match="Database session factory is not initialized",
    ):
        get_session_factory(request)


def test_none_session_factory_raises_error(
    database_app: FastAPI,
    database_request: Request,
):
    database_app.state.session_factory = None

    with pytest.raises(
        RuntimeError,
        match="Database session factory is not initialized",
    ):
        get_session_factory(database_request)


@pytest.mark.asyncio
async def test_dependency_yields_async_session(
    database_request: Request,
):
    dependency = get_db_session(database_request)

    try:
        session = await anext(dependency)

        assert isinstance(session, AsyncSession)
    finally:
        await dependency.aclose()  # type: ignore


@pytest.mark.asyncio
async def test_session_uses_correct_engine(
    database_request: Request,
    database_engine: Any,
):
    dependency = get_db_session(database_request)

    try:
        session = await anext(dependency)

        assert session.bind is database_engine
    finally:
        await dependency.aclose()  # type: ignore


@pytest.mark.asyncio
async def test_dependencies_create_independent_sessions(
    database_request: Request,
):
    first_dependency = get_db_session(database_request)
    second_dependency = get_db_session(database_request)

    try:
        first = await anext(first_dependency)
        second = await anext(second_dependency)

        assert first is not second
    finally:
        await first_dependency.aclose()  # type: ignore
        await second_dependency.aclose()  # type: ignore


@pytest.mark.asyncio
async def test_session_creation_does_not_open_connection(
    database_request: Request,
    database_engine: Any,
):
    dependency = get_db_session(database_request)

    try:
        await anext(dependency)

        assert database_engine.pool.checkedout() == 0
        assert database_engine.pool.checkedin() == 0
    finally:
        await dependency.aclose()  # type: ignore


@pytest.mark.asyncio
async def test_dependency_creates_one_session(
    database_request: Request,
    mocked_session_factory: Any,
):
    factory, session, context_manager = mocked_session_factory

    dependency = get_db_session(database_request)

    try:
        result = await anext(dependency)

        assert result is session

        factory.assert_called_once()
        context_manager.__aenter__.assert_awaited_once()
    finally:
        await dependency.aclose()  # type: ignore


@pytest.mark.asyncio
async def test_dependency_releases_session(
    database_request: Request,
    mocked_session_factory: Any,
):
    _, _, context_manager = mocked_session_factory

    dependency = get_db_session(database_request)

    await anext(dependency)

    with pytest.raises(StopAsyncIteration):
        await anext(dependency)  # type: ignore

    context_manager.__aexit__.assert_awaited_once_with(
        None,
        None,
        None,
    )


@pytest.mark.asyncio
async def test_dependency_releases_session_on_exception(
    database_request: Request,
    mocked_session_factory: Any,
):
    _, _, context_manager = mocked_session_factory

    dependency = get_db_session(database_request)

    await anext(dependency)

    with pytest.raises(ValueError, match="Operation failed"):
        await dependency.athrow(  # type: ignore
            ValueError("Operation failed")
        )

    context_manager.__aexit__.assert_awaited_once()  # type: ignore


@pytest.mark.asyncio
async def test_dependency_does_not_commit_automatically(
    database_request: Request,
    mocked_session_factory: Any,
):
    _, session, _ = mocked_session_factory

    dependency = get_db_session(database_request)

    await anext(dependency)

    with pytest.raises(StopAsyncIteration):
        await anext(dependency)

    session.commit.assert_not_awaited()


def test_session_dependency_with_fastapi_endpoint(
    database_app,  # type: ignore
):
    @database_app.get("/test/session")  # type: ignore
    async def endpoint(session: SessionDep):
        return {
            "is_async_session": isinstance(
                session,
                AsyncSession,
            ),  # type: ignore
            "has_transaction": session.in_transaction(),
        }

    with TestClient(database_app) as client:  # type: ignore
        response = client.get("/test/session")

    assert response.status_code == 200
    assert response.json() == {
        "is_async_session": True,
        "has_transaction": False,
    }


def test_fastapi_releases_session_after_endpoint(
    database_app,  # type: ignore
    mocked_session_factory: Any,
):
    _, _, context_manager = mocked_session_factory

    @database_app.get("/test/session")  # type: ignore
    async def endpoint(session: SessionDep):
        return {"status": "ok"}

    with TestClient(database_app) as client:  # type: ignore
        response = client.get("/test/session")

    assert response.status_code == 200

    context_manager.__aexit__.assert_awaited_once()  # type: ignore
