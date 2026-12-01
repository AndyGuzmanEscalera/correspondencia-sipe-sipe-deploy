"""Add optional institutional contract classification to employees."""
from alembic import op
import sqlalchemy as sa

revision = "o1b2c3d4e5f6"
down_revision = "n1b2c3d4e5f6"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("employees", sa.Column("contract_type", sa.String(length=20), nullable=True))
    op.create_check_constraint(
        "ck_employees_contract_type",
        "employees",
        "contract_type IS NULL OR contract_type IN ('PLANTA', 'CONSULTOR', 'EVENTUAL')",
    )


def downgrade():
    op.drop_constraint("ck_employees_contract_type", "employees", type_="check")
    op.drop_column("employees", "contract_type")
