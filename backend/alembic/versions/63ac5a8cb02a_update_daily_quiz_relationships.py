
"""update daily quiz relationships

Revision ID: 63ac5a8cb02a
Revises: 746035ce0a3b
"""

from alembic import op
import sqlalchemy as sa

revision = "63ac5a8cb02a"
down_revision = "746035ce0a3b"
branch_labels = None
depends_on = None


# Give existing unnamed SQLite foreign keys predictable names.
FK_NAMING = {
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s"
}


def upgrade() -> None:

    # 1. Add unique constraints to curriculum words.
    with op.batch_alter_table(
        "daily_curriculum_words"
    ) as batch_op:

        batch_op.create_unique_constraint(
            "uq_curriculum_position",
            ["curriculum_id", "position"]
        )

        batch_op.create_unique_constraint(
            "uq_curriculum_vocabulary",
            ["curriculum_id", "vocabulary_id"]
        )

    # 2. Change quiz attempts to use learning sessions.
    with op.batch_alter_table(
        "daily_quiz_attempts",
        naming_convention=FK_NAMING
    ) as batch_op:

        batch_op.add_column(
            sa.Column("session_id", sa.Integer(), nullable=False)
        )

        batch_op.drop_constraint(
            batch_op.f("fk_daily_quiz_attempts_user_id_users"),
            type_="foreignkey"
        )

        batch_op.drop_constraint(
            batch_op.f(
                "fk_daily_quiz_attempts_curriculum_id_daily_curriculum"
            ),
            type_="foreignkey"
        )

        batch_op.create_foreign_key(
            "fk_daily_quiz_attempts_session_id_daily_learning_sessions",
            "daily_learning_sessions",
            ["session_id"],
            ["id"]
        )

        batch_op.drop_column("user_id")
        batch_op.drop_column("curriculum_id")

    # 3. Connect quiz questions to individual curriculum words.
    with op.batch_alter_table(
        "daily_quiz_questions",
        naming_convention=FK_NAMING
    ) as batch_op:

        batch_op.add_column(
            sa.Column("curriculum_word_id", sa.Integer(), nullable=False)
        )

        batch_op.drop_constraint(
            batch_op.f("uq_quiz_curriculum_position"),
            type_="unique"
        )

        batch_op.create_unique_constraint(
            "uq_quiz_word_position",
            ["curriculum_word_id", "position"]
        )

        batch_op.drop_constraint(
            batch_op.f(
                "fk_daily_quiz_questions_curriculum_id_daily_curriculum"
            ),
            type_="foreignkey"
        )

        batch_op.create_foreign_key(
            "fk_daily_quiz_questions_curriculum_word_id_daily_curriculum_words",
            "daily_curriculum_words",
            ["curriculum_word_id"],
            ["id"]
        )

        batch_op.drop_column("curriculum_id")

    # 4. Make vocabulary level mandatory.
    with op.batch_alter_table("vocabulary") as batch_op:

        batch_op.alter_column(
            "level",
            existing_type=sa.VARCHAR(),
            nullable=False
        )


def downgrade() -> None:

    # Reverse the vocabulary change.
    with op.batch_alter_table("vocabulary") as batch_op:

        batch_op.alter_column(
            "level",
            existing_type=sa.VARCHAR(),
            nullable=True
        )

    # Restore the old quiz-question relationship.
    with op.batch_alter_table(
        "daily_quiz_questions",
        naming_convention=FK_NAMING
    ) as batch_op:

        batch_op.add_column(
            sa.Column("curriculum_id", sa.Integer(), nullable=False)
        )

        batch_op.drop_constraint(
            batch_op.f(
                "fk_daily_quiz_questions_curriculum_word_id_daily_curriculum_words"
            ),
            type_="foreignkey"
        )

        batch_op.create_foreign_key(
            "fk_daily_quiz_questions_curriculum_id_daily_curriculum",
            "daily_curriculum",
            ["curriculum_id"],
            ["id"]
        )

        batch_op.drop_constraint(
            batch_op.f("uq_quiz_word_position"),
            type_="unique"
        )

        batch_op.create_unique_constraint(
            "uq_quiz_curriculum_position",
            ["curriculum_id", "position"]
        )

        batch_op.drop_column("curriculum_word_id")

    # Restore the old quiz-attempt relationships.
    with op.batch_alter_table(
        "daily_quiz_attempts",
        naming_convention=FK_NAMING
    ) as batch_op:

        batch_op.add_column(
            sa.Column("user_id", sa.Integer(), nullable=False)
        )

        batch_op.add_column(
            sa.Column("curriculum_id", sa.Integer(), nullable=False)
        )

        batch_op.drop_constraint(
            batch_op.f(
                "fk_daily_quiz_attempts_session_id_daily_learning_sessions"
            ),
            type_="foreignkey"
        )

        batch_op.create_foreign_key(
            "fk_daily_quiz_attempts_user_id_users",
            "users",
            ["user_id"],
            ["id"]
        )

        batch_op.create_foreign_key(
            "fk_daily_quiz_attempts_curriculum_id_daily_curriculum",
            "daily_curriculum",
            ["curriculum_id"],
            ["id"]
        )

        batch_op.drop_column("session_id")

    # Remove the new curriculum-word constraints.
    with op.batch_alter_table("daily_curriculum_words") as batch_op:

        batch_op.drop_constraint(
            "uq_curriculum_vocabulary",
            type_="unique"
        )

        batch_op.drop_constraint(
            "uq_curriculum_position",
            type_="unique"
        )
