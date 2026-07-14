"""create employees table

Revision ID: 0001_create_employees
"""
from alembic import op
import sqlalchemy as sa
revision = "0001_create_employees"
down_revision = None
branch_labels = None
depends_on = None
def upgrade() -> None:
    bind = op.get_bind()
    if "employees" not in sa.inspect(bind).get_table_names():
        op.create_table("employees", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("name", sa.String(255), nullable=False), sa.Column("email", sa.String(320), nullable=False), sa.Column("department", sa.String(255), nullable=False), sa.Column("salary", sa.Numeric(12, 2), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False))
        op.create_index("ix_employees_email", "employees", ["email"], unique=True)
def downgrade() -> None:
    op.drop_index("ix_employees_email", table_name="employees")
    op.drop_table("employees")
