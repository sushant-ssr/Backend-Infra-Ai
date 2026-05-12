"""Added content table to Task table

Revision ID: 35d5bf9fcabd
Revises: 94f07e93ade2
Create Date: 2026-05-02 17:32:51.080222

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '35d5bf9fcabd'
down_revision: Union[str, Sequence[str], None] = '94f07e93ade2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('tasks', sa.Column('content', sa.String(), nullable=False))
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('tasks', 'content')
    pass
