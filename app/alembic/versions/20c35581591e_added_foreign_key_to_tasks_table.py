"""Added foreign key to tasks table

Revision ID: 20c35581591e
Revises: 332d82860f83
Create Date: 2026-05-02 18:51:11.222134

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '20c35581591e'
down_revision: Union[str, Sequence[str], None] = '332d82860f83'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('tasks', sa.Column('owner_id', sa.Integer(), nullable=False))
    op.create_foreign_key('tasks_users_fk', source_table='tasks', referent_table='users', local_cols=['owner_id'], remote_cols=['id'], ondelete='CASCADE')
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(constraint_name='tasks_users_fk', table_name='tasks')
    op.drop_column('tasks','owner_id')
    pass
