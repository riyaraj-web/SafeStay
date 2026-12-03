"""Pytest configuration and fixtures"""
import pytest
import asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.core.database import Base
from app.models import *
from app.core.database import get_db
from app.main import app


# Test database URL
database_url = make_url(settings.database_url)
if database_url.database is None:
    raise ValueError("DATABASE_URL must name a database to derive the isolated test database")
TEST_DATABASE_URL = database_url.set(database=f"{database_url.database}_test").render_as_string(
    hide_password=False
)


@pytest.fixture(scope="function", autouse=True)
async def override_db_dependency(db_session):
    """Bind API requests to the isolated test session."""
    async def override():
        yield db_session

    app.dependency_overrides[get_db] = override
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_session():
    """Create test database session"""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        poolclass=NullPool,
        connect_args={"statement_cache_size": 0},
    )
    
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session
    
    await engine.dispose()
