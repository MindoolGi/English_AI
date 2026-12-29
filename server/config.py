"""Application settings, read from environment variables and checked at startup (CODE-04)."""

from enum import StrEnum
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Environment(StrEnum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class DatabaseSettings(BaseSettings):
    """Kept separate because migrations need the database but not the web settings."""

    model_config = SettingsConfigDict(env_prefix="DB_")

    host: str
    port: int = 5432
    name: str
    user: str
    password: SecretStr = Field(min_length=1)

    @property
    def url(self) -> URL:
        # URL.create escapes special characters in the password.
        return URL.create(
            "postgresql+psycopg",
            username=self.user,
            password=self.password.get_secret_value(),
            host=self.host,
            port=self.port,
            database=self.name,
        )


class Settings(BaseSettings):
    environment: Environment = Environment.PRODUCTION
    host: str = "127.0.0.1"
    port: int = 8000
    web_dist: Path = PROJECT_ROOT / "web" / "dist"

    @property
    def docs_enabled(self) -> bool:
        return self.environment is Environment.DEVELOPMENT
