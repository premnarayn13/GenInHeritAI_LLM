"""Initial schema with immutable ledger_versions trigger and RLS helpers.

Revision ID: 0001
Revises:
Create Date: 2025-01-01 00:00:00
"""

from __future__ import annotations

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    from app.store.models import Base

    Base.metadata.create_all(bind=bind)

    if bind.dialect.name == "postgresql":
        op.execute(
            """
            CREATE OR REPLACE FUNCTION prevent_ledger_mutation()
            RETURNS trigger AS $$
            BEGIN
                RAISE EXCEPTION 'ledger_versions is immutable (append-only)';
            END;
            $$ LANGUAGE plpgsql;
            """
        )
        op.execute(
            """
            CREATE TRIGGER trg_ledger_versions_immutable
            BEFORE UPDATE OR DELETE ON ledger_versions
            FOR EACH ROW EXECUTE FUNCTION prevent_ledger_mutation();
            """
        )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute("DROP TRIGGER IF EXISTS trg_ledger_versions_immutable ON ledger_versions;")
        op.execute("DROP FUNCTION IF EXISTS prevent_ledger_mutation();")

    from app.store.models import Base

    Base.metadata.drop_all(bind=bind)
