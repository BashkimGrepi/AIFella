from collections.abc import AsyncIterator
from typing import Annotated, cast

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import Settings


def get_app_settings(request: Request) -> Settings:
    return cast(Settings, request.app.state.settings)


def get_session_factory(request: Request) -> async_sessionmaker[AsyncSession]:
    factory = getattr(request.app.state, "session_factory", None)

    if factory is None:
        raise RuntimeError("Database session factory is not initialized")

    return factory


async def get_db_session(
    request: Request,
) -> AsyncIterator[AsyncSession]:
    factory = get_session_factory(request)

    async with factory() as session:
        yield session


SettingsDep = Annotated[Settings, Depends(get_app_settings)]

SessionDep = Annotated[AsyncSession, Depends(get_db_session)]
