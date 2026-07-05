from typing import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.model_base import Base
from app.core.settings import settings

engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
    class_=AsyncSession,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def init_db():
    async with engine.begin() as conn:
        print("Database connection test:")
        statement = text("SELECT 'it works';")
        res = await conn.execute(statement)
        print(res.all())
        import app.auth.models
        import app.posts.models

        await conn.run_sync(Base.metadata.create_all)


async def dispose_db():
    await engine.dispose()
