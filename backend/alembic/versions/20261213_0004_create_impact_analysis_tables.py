"""create persisted impact analyses

Revision ID: 20261213_0004
Revises: 20261213_0003
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261213_0004"
down_revision: Union[str, None] = "20261213_0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "impact_analyses",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("workspace_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("entity_name", sa.String(length=255), nullable=False),
        sa.Column("change_type", sa.String(length=48), nullable=False),
        sa.Column("request_payload", sa.JSON(), nullable=False),
        sa.Column("result_payload", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_impact_analyses_user_id", "impact_analyses", ["user_id"])
    op.create_index("ix_impact_analyses_workspace_id", "impact_analyses", ["workspace_id"])
    op.create_index("ix_impact_analyses_user_workspace_created", "impact_analyses", ["user_id", "workspace_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_impact_analyses_user_workspace_created", table_name="impact_analyses")
    op.drop_index("ix_impact_analyses_workspace_id", table_name="impact_analyses")
    op.drop_index("ix_impact_analyses_user_id", table_name="impact_analyses")
    op.drop_table("impact_analyses")
