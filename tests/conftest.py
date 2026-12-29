from pathlib import Path

import pytest

from server.config import DatabaseSettings, Environment, Settings


@pytest.fixture
def web_dist(tmp_path: Path) -> Path:
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<html>app</html>", encoding="utf-8")
    (dist / "assets" / "app-abc123.js").write_text("//", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
    return dist


@pytest.fixture
def settings(web_dist: Path) -> Settings:
    return Settings(environment=Environment.PRODUCTION, web_dist=web_dist)


@pytest.fixture
def unreachable_database() -> DatabaseSettings:
    # Port 1 refuses connections, so these tests need no database.
    return DatabaseSettings.model_validate(
        {"host": "127.0.0.1", "port": 1, "name": "x", "user": "x", "password": "p@ss/word"}
    )
