"""Create the names table, and let the server's login read and add rows.

Revision ID: 0001
Revises:
Create Date: 2026-12-27
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Made by deploy/postgres/create-app-login.sh when Postgres first starts.
APP_LOGIN = "names_app"


def upgrade() -> None:
    # Drafted by: alembic revision --autogenerate (from db/tables.py)
    op.create_table(
        "names",
        sa.Column("id", sa.Integer(), sa.Identity(always=False), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("meaning", sa.String(length=500), nullable=False),
        sa.Column(
            "saved_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    # Added by hand: autogenerate doesn't know about logins.
    # The server's login may read and add rows. No UPDATE, no DELETE, no DROP.
    op.execute(f"GRANT SELECT, INSERT ON names TO {APP_LOGIN}")


def downgrade() -> None:
    # Dropping the table also removes its grants.
    op.drop_table("names")
