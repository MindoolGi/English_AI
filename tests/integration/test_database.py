import uuid

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from fastapi.testclient import TestClient
from sqlalchemy import Engine, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from server.config import DatabaseSettings, Settings
from server.main import create_app
from server.models import Attempt, Base, User


def test_test_04_migrations_build_the_models(engine: Engine, alembic_config: Config) -> None:
    command.upgrade(alembic_config, "head")
    with engine.connect() as connection:
        context = MigrationContext.configure(connection)
        assert compare_metadata(context, Base.metadata) == []


def test_test_04_each_migration_can_go_up_down_and_up(
    engine: Engine, alembic_config: Config
) -> None:
    scripts = ScriptDirectory.from_config(alembic_config)
    for script in reversed(list(scripts.walk_revisions())):
        command.upgrade(alembic_config, script.revision)
        command.downgrade(alembic_config, "-1")
        command.upgrade(alembic_config, script.revision)
    command.downgrade(alembic_config, "base")
    assert inspect(engine).get_table_names() == ["alembic_version"]


def test_deleting_a_user_deletes_their_records(engine: Engine, alembic_config: Config) -> None:
    command.upgrade(alembic_config, "head")
    with Session(engine) as session:
        users = [
            User(username=name, password_hash="x", nickname="n") for name in ("user_a", "user_b")
        ]
        session.add_all(users)
        session.flush()
        # The same record ID may exist for two users.
        record_id = uuid.uuid4()
        session.add_all(
            Attempt(user_id=u.id, id=record_id, item_id="i", type="grammar", is_correct=True)
            for u in users
        )
        session.commit()
        session.execute(text("DELETE FROM users WHERE username = 'user_a'"))
        session.commit()
        assert session.execute(text("SELECT count(*) FROM attempts")).scalar_one() == 1


@pytest.mark.parametrize(
    "values",
    [
        {"username": "UPPER"},
        {"username": "abc"},
        {"nickname": ""},
        {"level": "C2"},
        {"daily_goal": 4},
    ],
)
def test_the_database_rejects_invalid_users(
    engine: Engine, alembic_config: Config, values: dict[str, object]
) -> None:
    command.upgrade(alembic_config, "head")
    valid: dict[str, object] = {"username": "valid_1", "password_hash": "x", "nickname": "n"}
    with Session(engine) as session, pytest.raises(IntegrityError):
        session.add(User(**(valid | values)))
        session.flush()


def test_ready_with_a_database(
    engine: Engine, settings: Settings, database: DatabaseSettings
) -> None:
    with TestClient(create_app(settings, database)) as client:
        assert client.get("/api/health/ready").status_code == 200
