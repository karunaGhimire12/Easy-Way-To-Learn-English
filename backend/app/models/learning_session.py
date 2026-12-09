#backend/app/models/leaning_session.py

from ..database import Base

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint
)

from sqlalchemy.sql import func
from sqlalchemy.orm import relationship


# Tracks the session's learning and quiz lifecycle
class DailyLearningSession(Base):
    __tablename__ = "daily_learning_sessions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Number of NEW words selected by the user (5 or 10)
    daily_word_goal = Column(Integer, nullable=False)

    # learning -> quiz -> completed
    status = Column(
        String,
        default="learning",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    learning_completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    user = relationship(
        "User",
        back_populates="learning_sessions"
    )

    session_words = relationship(
        "DailyLearningSessionWord",
        back_populates="session",
        cascade="all, delete-orphan"
    )

    quiz_attempts = relationship(
        "DailyQuizAttempt",
        back_populates="session",
        cascade="all, delete-orphan"
    )


class DailyLearningSessionWord(Base):
    __tablename__ = "daily_learning_session_words"

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "curriculum_word_id",
            name="uq_session_curriculum_word"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("daily_learning_sessions.id"),
        nullable=False
    )

    curriculum_word_id = Column(
        Integer,
        ForeignKey("daily_curriculum_words.id"),
        nullable=False
    )

    session = relationship(
        "DailyLearningSession",
        back_populates="session_words"
    )

    curriculum_word = relationship(
        "DailyCurriculumWord",
        back_populates="session_entries"
    )
