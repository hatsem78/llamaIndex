"""create todos table

Revision ID: b3d6ed0b4527
Revises: 
Create Date: 2026-05-13 12:22:50.976024

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b3d6ed0b4527'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'todos',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.Text, nullable=False),
        sa.Column('completed', sa.BOOLEAN),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("drop table todos;")
