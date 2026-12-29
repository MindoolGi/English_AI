import os
import subprocess
import sys

import pytest
from pydantic import ValidationError

from server.config import DatabaseSettings, Environment, Settings


def test_password_is_escaped_in_the_url_and_hidden(unreachable_database: DatabaseSettings) -> None:
    assert unreachable_database.url.password == "p@ss/word"
    assert "p%40ss%2Fword" in unreachable_database.url.render_as_string(hide_password=False)
    assert "p@ss" not in repr(unreachable_database)
    assert "p%40ss" not in str(unreachable_database.url)


def test_the_safest_environment_is_the_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ENVIRONMENT", raising=False)
    assert Settings().environment is Environment.PRODUCTION


def test_empty_password_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DB_PASSWORD", "")
    with pytest.raises(ValidationError):
        DatabaseSettings(host="x", name="x", user="x")


def test_code_04_startup_reports_missing_settings() -> None:
    env = {key: value for key, value in os.environ.items() if not key.startswith("DB_")}
    env |= {"PYTHONIOENCODING": "utf-8", "ENVIRONMENT": "private-value"}
    result = subprocess.run(
        [sys.executable, "-m", "server"], env=env, capture_output=True, encoding="utf-8", timeout=30
    )
    assert result.returncode == 1
    assert "environment" in result.stderr
    assert "private-value" not in result.stderr
    assert "Traceback" not in result.stderr
