""" add last completed date 

Revision ID: 58c57062a724
Revises: 8edf28b6dfe9
Create Date: 2026-12-05 19:13:49.528700

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '58c57062a724'
down_revision: Union[str, Sequence[str], None] = '8edf28b6dfe9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    with op.batch_alter_table('user_learning_progress', schema=None) as batch_op:
        batch_op.add_column(sa.Column('last_completed_date', sa.Date(), nullable=True))

   


def downgrade() -> None:
    
    with op.batch_alter_table('user_learning_progress', schema=None) as batch_op:
        batch_op.drop_column('last_completed_date')

