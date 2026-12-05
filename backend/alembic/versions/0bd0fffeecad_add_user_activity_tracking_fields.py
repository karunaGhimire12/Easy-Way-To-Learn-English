"""add user activity tracking fields

Revision ID: 0bd0fffeecad
Revises: 655164edbe26
Create Date: 2026-12-04 18:16:23.016075

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0bd0fffeecad'
down_revision: Union[str, Sequence[str], None] = '655164edbe26'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    with op.batch_alter_table('users', schema=None) as batch_op:

        batch_op.add_column(
            sa.Column(
                'streak_freeze_available',
                sa.Integer(),
                server_default=sa.text("1"),
                nullable=False
            )
        )

        batch_op.add_column(
            sa.Column('last_activity_date', sa.Date(), nullable=True)
        )

        batch_op.add_column(
            sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True)
        )

        batch_op.alter_column(
            'auth_provider',
            existing_type=sa.VARCHAR(),
            nullable=False
        )

        batch_op.alter_column(
            'level',
            existing_type=sa.VARCHAR(),
            nullable=False
        )

        batch_op.alter_column(
            'xp',
            existing_type=sa.INTEGER(),
            nullable=False
        )

        batch_op.alter_column(
            'streak',
            existing_type=sa.INTEGER(),
            nullable=False
        )

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column(
            'streak_freeze_available',
            existing_type=sa.INTEGER(),
            server_default=None,
            existing_nullable=False
        )


def downgrade() -> None:

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column('streak',
               existing_type=sa.INTEGER(),
               nullable=True)
        batch_op.alter_column('xp',
               existing_type=sa.INTEGER(),
               nullable=True)
        batch_op.alter_column('level',
               existing_type=sa.VARCHAR(),
               nullable=True)
        batch_op.alter_column('auth_provider',
               existing_type=sa.VARCHAR(),
               nullable=True)
        batch_op.drop_column('updated_at')
        batch_op.drop_column('last_activity_date')
        batch_op.drop_column('streak_freeze_available')


