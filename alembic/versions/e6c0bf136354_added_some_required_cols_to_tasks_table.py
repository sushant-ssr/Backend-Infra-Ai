"""Added some required cols to tasks table

Revision ID: e6c0bf136354
Revises: 20c35581591e
Create Date: 2026-05-02 19:07:07.286978

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e6c0bf136354'
down_revision: Union[str, Sequence[str], None] = '20c35581591e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('tasks',sa.Column('completed', sa.Boolean(), server_default='False', nullable=False))
    op.add_column('tasks', sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('now()')))
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('tasks', 'completed')
    op.drop_column('tasks', 'created_at')
    pass
