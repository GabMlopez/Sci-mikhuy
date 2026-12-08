"""Create anonymous sessions and questionnaires."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "questionnaires",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("eating_habits", postgresql.JSONB(), nullable=False),
        sa.Column("preferred_foods", postgresql.ARRAY(sa.Text()), server_default="{}", nullable=False),
        sa.Column("child_name", sa.String(100), nullable=False),
        sa.Column("child_age", sa.SmallInteger(), nullable=False),
        sa.Column("child_weight_kg", sa.Numeric(5, 2), nullable=False),
        sa.Column("child_height_cm", sa.Numeric(5, 2), nullable=False),
        sa.Column("sex_for_equation", sa.String(10), nullable=False),
        sa.Column("activity_level", sa.String(20), nullable=False),
        sa.Column("consent_accepted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("kcal_target", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_questionnaires_session_created", "questionnaires", ["session_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_questionnaires_session_created", table_name="questionnaires")
    op.drop_table("questionnaires")
    op.drop_table("sessions")
