"""create ingestion staging and approval tables

Revision ID: 20261213_0005
Revises: 20261213_0004
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "20261213_0005"
down_revision: Union[str, None] = "20261213_0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table("ingestion_jobs",
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("user_id", sa.Uuid(), nullable=False), sa.Column("workspace_id", sa.Uuid(), nullable=False),
        sa.Column("source_name", sa.String(255), nullable=False), sa.Column("source_format", sa.String(12), nullable=False), sa.Column("status", sa.String(32), nullable=False), sa.Column("stage", sa.String(48), nullable=False), sa.Column("progress", sa.Integer(), nullable=False), sa.Column("entities", sa.JSON(), nullable=False), sa.Column("relationships", sa.JSON(), nullable=False), sa.Column("entity_count", sa.Integer(), nullable=False), sa.Column("relationship_count", sa.Integer(), nullable=False), sa.Column("error_count", sa.Integer(), nullable=False), sa.Column("duplicate_count", sa.Integer(), nullable=False), sa.Column("error_message", sa.Text(), nullable=True), sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"), sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_ingestion_jobs_user_id", "ingestion_jobs", ["user_id"]); op.create_index("ix_ingestion_jobs_workspace_id", "ingestion_jobs", ["workspace_id"]); op.create_index("ix_ingestion_jobs_user_workspace_created", "ingestion_jobs", ["user_id", "workspace_id", "created_at"])
    op.create_table("ingestion_sources", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("job_id", sa.Uuid(), nullable=False), sa.Column("original_filename", sa.String(255), nullable=False), sa.Column("content_type", sa.String(120), nullable=False), sa.Column("size_bytes", sa.Integer(), nullable=False), sa.Column("sha256", sa.String(64), nullable=False), sa.ForeignKeyConstraint(["job_id"], ["ingestion_jobs.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id")); op.create_index("ix_ingestion_sources_job_id", "ingestion_sources", ["job_id"])
    op.create_table("ingestion_versions", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("job_id", sa.Uuid(), nullable=False), sa.Column("workspace_id", sa.Uuid(), nullable=False), sa.Column("version_number", sa.Integer(), nullable=False), sa.Column("published_entities", sa.Integer(), nullable=False), sa.Column("published_relationships", sa.Integer(), nullable=False), sa.ForeignKeyConstraint(["job_id"], ["ingestion_jobs.id"], ondelete="CASCADE"), sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id")); op.create_index("ix_ingestion_versions_job_id", "ingestion_versions", ["job_id"]); op.create_index("ix_ingestion_versions_workspace_id", "ingestion_versions", ["workspace_id"])
    op.create_table("ingestion_approvals", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("job_id", sa.Uuid(), nullable=False), sa.Column("user_id", sa.Uuid(), nullable=False), sa.Column("approved", sa.Boolean(), nullable=False), sa.Column("comment", sa.Text(), nullable=False), sa.ForeignKeyConstraint(["job_id"], ["ingestion_jobs.id"], ondelete="CASCADE"), sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id")); op.create_index("ix_ingestion_approvals_job_id", "ingestion_approvals", ["job_id"], unique=True)
    op.create_table("ingestion_errors", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("job_id", sa.Uuid(), nullable=False), sa.Column("stage", sa.String(48), nullable=False), sa.Column("message", sa.Text(), nullable=False), sa.Column("record_reference", sa.String(255), nullable=True), sa.ForeignKeyConstraint(["job_id"], ["ingestion_jobs.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id")); op.create_index("ix_ingestion_errors_job_id", "ingestion_errors", ["job_id"])


def downgrade() -> None:
    for index, table in [("ix_ingestion_errors_job_id", "ingestion_errors"), ("ix_ingestion_approvals_job_id", "ingestion_approvals"), ("ix_ingestion_versions_workspace_id", "ingestion_versions"), ("ix_ingestion_versions_job_id", "ingestion_versions"), ("ix_ingestion_sources_job_id", "ingestion_sources"), ("ix_ingestion_jobs_user_workspace_created", "ingestion_jobs"), ("ix_ingestion_jobs_workspace_id", "ingestion_jobs"), ("ix_ingestion_jobs_user_id", "ingestion_jobs")]: op.drop_index(index, table_name=table)
    for table in ("ingestion_errors", "ingestion_approvals", "ingestion_versions", "ingestion_sources", "ingestion_jobs"): op.drop_table(table)
