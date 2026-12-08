"""Align preferred_foods with the PostgreSQL TEXT[] data model."""

from alembic import op
from sqlalchemy import inspect
from sqlalchemy.dialects import postgresql

revision = "0002_preferred_foods_array"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    column = next((item for item in inspect(bind).get_columns("questionnaires") if item["name"] == "preferred_foods"), None)
    if column is not None and isinstance(column["type"], postgresql.JSONB):
        op.execute("""
            CREATE FUNCTION _jsonb_to_text_array(value jsonb) RETURNS text[]
            LANGUAGE plpgsql IMMUTABLE AS $$
            DECLARE result text[];
            BEGIN
                SELECT array_agg(item) INTO result FROM jsonb_array_elements_text(value) AS item;
                RETURN COALESCE(result, ARRAY[]::text[]);
            END;
            $$
        """)
        op.execute("ALTER TABLE questionnaires ALTER COLUMN preferred_foods DROP DEFAULT")
        op.alter_column(
            "questionnaires",
            "preferred_foods",
            type_=postgresql.ARRAY(postgresql.TEXT()),
            existing_type=postgresql.JSONB(),
            existing_nullable=False,
            postgresql_using="_jsonb_to_text_array(preferred_foods)",
        )
        op.execute("ALTER TABLE questionnaires ALTER COLUMN preferred_foods SET DEFAULT '{}'")
        op.execute("DROP FUNCTION _jsonb_to_text_array(jsonb)")


def downgrade() -> None:
    bind = op.get_bind()
    column = next((item for item in inspect(bind).get_columns("questionnaires") if item["name"] == "preferred_foods"), None)
    if column is not None and isinstance(column["type"], postgresql.ARRAY):
        op.execute("ALTER TABLE questionnaires ALTER COLUMN preferred_foods DROP DEFAULT")
        op.alter_column(
            "questionnaires",
            "preferred_foods",
            type_=postgresql.JSONB(),
            existing_type=postgresql.ARRAY(postgresql.TEXT()),
            existing_nullable=False,
            postgresql_using="to_jsonb(preferred_foods)",
        )
        op.execute("ALTER TABLE questionnaires ALTER COLUMN preferred_foods SET DEFAULT '[]'::jsonb")
