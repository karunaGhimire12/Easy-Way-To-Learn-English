
"""add daily word goal and rename curriculum timestamp

Revision ID: 38212ccbc80e
Revises: 0bd0fffeecad
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '38212ccbc80e'
down_revision: Union[str, Sequence[str], None] = '0bd0fffeecad'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # Rename the existing column without losing its data
    with op.batch_alter_table('daily_curriculum') as batch_op:
        batch_op.alter_column(
            'create_at',
            new_column_name='created_at',
            existing_type=sa.DateTime(timezone=True),
            existing_nullable=True,
            existing_server_default=sa.text('(CURRENT_TIMESTAMP)')
        )

    # Add daily_word_goal with a default for existing records
    with op.batch_alter_table('user_learning_progress') as batch_op:
        batch_op.add_column(
            sa.Column(
                'daily_word_goal',
                sa.Integer(),
                nullable=False,
                server_default=sa.text('5')
            )
        )


def downgrade() -> None:

    with op.batch_alter_table('user_learning_progress') as batch_op:
        batch_op.drop_column('daily_word_goal')

    with op.batch_alter_table('daily_curriculum') as batch_op:
        batch_op.alter_column(
            'created_at',
            new_column_name='create_at',
            existing_type=sa.DateTime(timezone=True),
            existing_nullable=True,
            existing_server_default=sa.text('(CURRENT_TIMESTAMP)')
        )
