import pytest

from app.core.config import Settings


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("postgres://user:pass@db:5432/app", "postgresql+asyncpg://user:pass@db:5432/app"),
        ("postgresql://user:pass@db:5432/app", "postgresql+asyncpg://user:pass@db:5432/app"),
        (
            "postgresql+asyncpg://user:pass@db:5432/app",
            "postgresql+asyncpg://user:pass@db:5432/app",
        ),
    ],
)
def test_database_url_uses_asyncpg(url, expected):
    assert Settings(DATABASE_URL=url).database_url == expected
