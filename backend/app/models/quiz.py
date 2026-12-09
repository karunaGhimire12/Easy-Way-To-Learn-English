#backend/app/models/quiz.py

from ..database import Base

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    UniqueConstraint
)

from sqlalchemy.sql import func
from sqlalchemy.orm import relationship


class DailyQuizAttempt(Base):
    __tablename__ = "daily_quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("daily_learning_sessions.id"),
        nullable=False
    )

    quiz_date = Column(Date, nullable=False)

    score = Column(Integer, default=0, nullable=False)

    total_questions = Column(Integer, nullable=False)

    is_completed = Column(
        Boolean,
        default=False,
        nullable=False
    )

    started_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    session = relationship(
        "DailyLearningSession",
        back_populates="quiz_attempts"
    )

    answers = relationship(
        "DailyQuizAnswer",
        back_populates="attempt",
        cascade="all, delete-orphan"
    )


class DailyQuizQuestion(Base):
    __tablename__ = "daily_quiz_questions"

    __table_args__ = (
        UniqueConstraint(
            "curriculum_word_id",
            "position",
            name="uq_quiz_word_position"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    curriculum_word_id = Column(
        Integer,
        ForeignKey("daily_curriculum_words.id"),
        nullable=False
    )

    question_text = Column(String, nullable=False)

    question_type = Column(String, nullable=False)

    explanation = Column(String, nullable=True)

    position = Column(Integer, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    curriculum_word = relationship(
        "DailyCurriculumWord",
        back_populates="quiz_questions"
    )

    options = relationship(
        "DailyQuizOption",
        back_populates="question",
        cascade="all, delete-orphan"
    )

    accepted_answers = relationship(
        "DailyQuizAcceptedAnswer",
        back_populates="question",
        cascade="all, delete-orphan"
    )

    answers = relationship(
        "DailyQuizAnswer",
        back_populates="question"
    )


class DailyQuizOption(Base):
    __tablename__ = "daily_quiz_options"

    id = Column(Integer, primary_key=True, index=True)

    question_id = Column(
        Integer,
        ForeignKey("daily_quiz_questions.id"),
        nullable=False
    )

    option_text = Column(String, nullable=False)

    is_correct = Column(
        Boolean,
        default=False,
        nullable=False
    )

    question = relationship(
        "DailyQuizQuestion",
        back_populates="options"
    )


class DailyQuizAcceptedAnswer(Base):
    __tablename__ = "daily_quiz_accepted_answers"

    id = Column(Integer, primary_key=True, index=True)

    question_id = Column(
        Integer,
        ForeignKey("daily_quiz_questions.id"),
        nullable=False
    )

    accepted_answer = Column(String, nullable=False)

    question = relationship(
        "DailyQuizQuestion",
        back_populates="accepted_answers"
    )


class DailyQuizAnswer(Base):
    __tablename__ = "daily_quiz_answers"

    __table_args__ = (
        UniqueConstraint(
            "attempt_id",
            "question_id",
            name="uq_attempt_question"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    attempt_id = Column(
        Integer,
        ForeignKey("daily_quiz_attempts.id"),
        nullable=False
    )

    question_id = Column(
        Integer,
        ForeignKey("daily_quiz_questions.id"),
        nullable=False
    )

    selected_option_id = Column(
        Integer,
        ForeignKey("daily_quiz_options.id"),
        nullable=True
    )

    submitted_answer = Column(String, nullable=True)

    is_correct = Column(
        Boolean,
        default=False,
        nullable=False
    )

    attempt_count = Column(
        Integer,
        default=1,
        nullable=False
    )

    xp_earned = Column(
        Integer,
        default=0,
        nullable=False
    )

    attempt = relationship(
        "DailyQuizAttempt",
        back_populates="answers"
    )

    question = relationship(
        "DailyQuizQuestion",
        back_populates="answers"
    )

    selected_option = relationship(
        "DailyQuizOption"
    )
