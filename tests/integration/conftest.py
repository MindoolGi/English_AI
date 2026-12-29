"""These tests need PostgreSQL (TEST-01). DB_* must point at an empty test database.

DB_USER needs permission to create schemas. Every test starts from an empty schema.
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import Engine, text

from server.config import PROJECT_ROOT, DatabaseSettings
from server.db import build_engine


@pytest.fixture(scope="session")
def database() -> DatabaseSettings:
    settings = DatabaseSettings()
    # The schema is dropped below, so never touch a database that is not for tests.
    if not settings.name.endswith("_test"):
        pytest.exit(f"DB_NAME must end with _test, got {settings.name!r}", returncode=2)
    return settings


@pytest.fixture
def alembic_config() -> Config:
    return Config(str(Path(PROJECT_ROOT) / "alembic.ini"))


@pytest.fixture
def engine(database: DatabaseSettings) -> Iterator[Engine]:
    engine = build_engine(database)
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    yield engine
    engine.dispose()
