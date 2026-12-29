"""Alembic environment. Connects as the owner role given in DB_USER."""

from alembic import context
from sqlalchemy import create_engine, pool

from server.config import DatabaseSettings
from server.models import Base


def run() -> None:
    engine = create_engine(DatabaseSettings().url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


run()
