"""add daily quiz tables

Revision ID: 746035ce0a3b
Revises: 58c57062a724
Create Date: 2026-12-06 17:06:02.138984

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '746035ce0a3b'
down_revision: Union[str, Sequence[str], None] = '58c57062a724'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    
    op.create_table('daily_quiz_attempts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('curriculum_id', sa.Integer(), nullable=False),
    sa.Column('quiz_date', sa.Date(), nullable=False),
    sa.Column('score', sa.Integer(), nullable=False),
    sa.Column('total_questions', sa.Integer(), nullable=False),
    sa.Column('is_completed', sa.Boolean(), nullable=False),
    sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=True),
    sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['curriculum_id'], ['daily_curriculum.id'], ),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('daily_quiz_attempts', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_daily_quiz_attempts_id'), ['id'], unique=False)

    op.create_table('daily_quiz_questions',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('curriculum_id', sa.Integer(), nullable=False),
    sa.Column('question_text', sa.String(), nullable=False),
    sa.Column('question_type', sa.String(), nullable=False),
    sa.Column('explanation', sa.String(), nullable=True),
    sa.Column('position', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=True),
    sa.ForeignKeyConstraint(['curriculum_id'], ['daily_curriculum.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('curriculum_id', 'position', name='uq_quiz_curriculum_position')
    )
    with op.batch_alter_table('daily_quiz_questions', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_daily_quiz_questions_id'), ['id'], unique=False)

    op.create_table('daily_quiz_accepted_answers',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('question_id', sa.Integer(), nullable=False),
    sa.Column('accepted_answer', sa.String(), nullable=False),
    sa.ForeignKeyConstraint(['question_id'], ['daily_quiz_questions.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('daily_quiz_accepted_answers', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_daily_quiz_accepted_answers_id'), ['id'], unique=False)

    op.create_table('daily_quiz_options',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('question_id', sa.Integer(), nullable=False),
    sa.Column('option_text', sa.String(), nullable=False),
    sa.Column('is_correct', sa.Boolean(), nullable=False),
    sa.ForeignKeyConstraint(['question_id'], ['daily_quiz_questions.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('daily_quiz_options', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_daily_quiz_options_id'), ['id'], unique=False)

    op.create_table('daily_quiz_answers',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('attempt_id', sa.Integer(), nullable=False),
    sa.Column('question_id', sa.Integer(), nullable=False),
    sa.Column('selected_option_id', sa.Integer(), nullable=True),
    sa.Column('submitted_answer', sa.String(), nullable=True),
    sa.Column('is_correct', sa.Boolean(), nullable=False),
    sa.Column('attempt_count', sa.Integer(), nullable=False),
    sa.Column('xp_earned', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['attempt_id'], ['daily_quiz_attempts.id'], ),
    sa.ForeignKeyConstraint(['question_id'], ['daily_quiz_questions.id'], ),
    sa.ForeignKeyConstraint(['selected_option_id'], ['daily_quiz_options.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('attempt_id', 'question_id', name='uq_attempt_question')
    )
    with op.batch_alter_table('daily_quiz_answers', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_daily_quiz_answers_id'), ['id'], unique=False)



def downgrade() -> None:
    """Downgrade schema."""

    with op.batch_alter_table('daily_quiz_answers', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_daily_quiz_answers_id'))

    op.drop_table('daily_quiz_answers')
    with op.batch_alter_table('daily_quiz_options', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_daily_quiz_options_id'))

    op.drop_table('daily_quiz_options')
    with op.batch_alter_table('daily_quiz_accepted_answers', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_daily_quiz_accepted_answers_id'))

    op.drop_table('daily_quiz_accepted_answers')
    with op.batch_alter_table('daily_quiz_questions', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_daily_quiz_questions_id'))

    op.drop_table('daily_quiz_questions')
    with op.batch_alter_table('daily_quiz_attempts', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_daily_quiz_attempts_id'))

    op.drop_table('daily_quiz_attempts')
  
