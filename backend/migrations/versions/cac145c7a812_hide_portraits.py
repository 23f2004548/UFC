"""Allow admins to suppress a mismatched portrait."""
from alembic import op
import sqlalchemy as sa

revision = "cac145c7a812"
down_revision = "b90852c14622"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("hidden_portrait", sa.Column("fighter", sa.String(160), primary_key=True))


def downgrade():
    op.drop_table("hidden_portrait")
