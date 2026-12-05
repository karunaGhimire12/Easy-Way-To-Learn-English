"""add completed word count 

Revision ID: 8edf28b6dfe9
Revises: 38212ccbc80e
Create Date: 2026-12-05 17:31:09.434399

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8edf28b6dfe9'
down_revision: Union[str, Sequence[str], None] = '38212ccbc80e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
   
    with op.batch_alter_table('user_learning_progress', schema=None) as batch_op:
        batch_op.add_column(sa.Column('completed_word_count', sa.Integer(),server_default='0', nullable=False))




def downgrade() -> None:
    

    with op.batch_alter_table('user_learning_progress', schema=None) as batch_op:
        batch_op.drop_column('completed_word_count')

