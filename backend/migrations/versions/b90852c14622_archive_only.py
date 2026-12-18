"""Retain account identities and retire the obsolete simulated season tables."""

from alembic import op
import sqlalchemy as sa

revision = "b90852c14622"
down_revision = "67dcabf0a8e8"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "archive_favorite",
        sa.Column("account", sa.Integer, sa.ForeignKey("account.id"), primary_key=True),
        sa.Column("fighter", sa.String(160), primary_key=True),
    )
    for table in ("round", "ranking", "fight", "favorite", "fighter", "event"):
        op.drop_table(table)


def downgrade():
    raise RuntimeError(
        "Restore the pre-upgrade database backup to return to the previous schema."
    )
