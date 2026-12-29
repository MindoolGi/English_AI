"""create tables

Revision ID: 0001
Revises:
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "login_failures",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("username", sa.String(length=20), nullable=False),
        sa.Column(
            "failed_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_login_failures")),
    )
    op.create_index(
        op.f("ix_login_failures_username_failed_at"),
        "login_failures",
        ["username", "failed_at"],
        unique=False,
    )
    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("username", sa.String(length=20), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("nickname", sa.String(length=20), nullable=False),
        sa.Column("level", sa.String(length=2), server_default="A2", nullable=False),
        sa.Column("daily_goal", sa.SmallInteger(), server_default="20", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("level IN ('A2', 'B1')", name=op.f("ck_users_level_allowed")),
        sa.CheckConstraint("username ~ '^[a-z0-9_]{4,20}$'", name=op.f("ck_users_username_format")),
        sa.CheckConstraint(
            "char_length(nickname) BETWEEN 1 AND 20", name=op.f("ck_users_nickname_length")
        ),
        sa.CheckConstraint("daily_goal BETWEEN 5 AND 100", name=op.f("ck_users_daily_goal_range")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_users")),
        sa.UniqueConstraint("username", name=op.f("uq_users_username")),
    )
    op.create_table(
        "attempts",
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("item_id", sa.String(length=64), nullable=False),
        sa.Column("question_no", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("type", sa.String(length=20), nullable=False),
        sa.Column("category", sa.String(length=30), nullable=True),
        sa.Column("is_correct", sa.Boolean(), nullable=False),
        sa.Column(
            "answered_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("question_no >= 0", name=op.f("ck_attempts_question_no_range")),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_attempts_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("user_id", "id", name=op.f("pk_attempts")),
    )
    op.create_index(
        op.f("ix_attempts_user_id_answered_at"),
        "attempts",
        ["user_id", "answered_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_attempts_user_id_item_id"), "attempts", ["user_id", "item_id"], unique=False
    )
    op.create_table(
        "self_ratings",
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("item_id", sa.String(length=64), nullable=False),
        sa.Column("rating", sa.String(length=10), nullable=False),
        sa.Column(
            "rated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.CheckConstraint(
            "rating IN ('good', 'different', 'again')", name=op.f("ck_self_ratings_rating_allowed")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_self_ratings_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "id", name=op.f("pk_self_ratings")),
    )
    op.create_index(
        op.f("ix_self_ratings_user_id_item_id"),
        "self_ratings",
        ["user_id", "item_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_self_ratings_user_id_rated_at"),
        "self_ratings",
        ["user_id", "rated_at"],
        unique=False,
    )
    op.create_table(
        "sessions",
        sa.Column("token_hash", sa.LargeBinary(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "octet_length(token_hash) = 32", name=op.f("ck_sessions_token_hash_length")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_sessions_user_id_users"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("token_hash", name=op.f("pk_sessions")),
    )
    op.create_index(op.f("ix_sessions_expires_at"), "sessions", ["expires_at"], unique=False)
    op.create_index(op.f("ix_sessions_user_id"), "sessions", ["user_id"], unique=False)
    op.create_table(
        "vocab_progress",
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("item_id", sa.String(length=64), nullable=False),
        sa.Column("box", sa.SmallInteger(), server_default="1", nullable=False),
        sa.Column("due_date", sa.Date(), nullable=False),
        sa.Column(
            "added_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.CheckConstraint("box BETWEEN 1 AND 5", name=op.f("ck_vocab_progress_box_range")),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_vocab_progress_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "item_id", name=op.f("pk_vocab_progress")),
    )
    op.create_index(
        op.f("ix_vocab_progress_user_id_due_date"),
        "vocab_progress",
        ["user_id", "due_date"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_vocab_progress_user_id_due_date"), table_name="vocab_progress")
    op.drop_table("vocab_progress")
    op.drop_index(op.f("ix_sessions_user_id"), table_name="sessions")
    op.drop_index(op.f("ix_sessions_expires_at"), table_name="sessions")
    op.drop_table("sessions")
    op.drop_index(op.f("ix_self_ratings_user_id_rated_at"), table_name="self_ratings")
    op.drop_index(op.f("ix_self_ratings_user_id_item_id"), table_name="self_ratings")
    op.drop_table("self_ratings")
    op.drop_index(op.f("ix_attempts_user_id_item_id"), table_name="attempts")
    op.drop_index(op.f("ix_attempts_user_id_answered_at"), table_name="attempts")
    op.drop_table("attempts")
    op.drop_table("users")
    op.drop_index(op.f("ix_login_failures_username_failed_at"), table_name="login_failures")
    op.drop_table("login_failures")
