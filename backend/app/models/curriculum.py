#backend/app/models/ccurriculum.py 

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


class DailyCurriculum(Base):
    __tablename__ = "daily_curriculum"

    id = Column(Integer, primary_key=True, index=True)
    day_number = Column(Integer, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user_progress = relationship(
        "UserLearningProgress",
        back_populates="current_curriculum"
    )

    curriculum_words = relationship(
        "DailyCurriculumWord",
        back_populates="curriculum",
        cascade="all, delete-orphan"
    )


class DailyCurriculumWord(Base):
    __tablename__ = "daily_curriculum_words"

    __table_args__ = (
        UniqueConstraint(
            "curriculum_id",
            "vocabulary_id",
            name="uq_curriculum_vocabulary"
        ),
        UniqueConstraint(
            "curriculum_id",
            "position",
            name="uq_curriculum_position"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    curriculum_id = Column(
        Integer,
        ForeignKey("daily_curriculum.id"),
        nullable=False
    )

    vocabulary_id = Column(
        Integer,
        ForeignKey("vocabulary.id"),
        nullable=False
    )

    position = Column(Integer, nullable=False)

    curriculum = relationship(
        "DailyCurriculum",
        back_populates="curriculum_words"
    )

    vocabulary = relationship(
        "Vocabulary",
        back_populates="curriculum_entries"
    )

    session_entries = relationship(
        "DailyLearningSessionWord",
        back_populates="curriculum_word"
    )

    quiz_questions = relationship(
        "DailyQuizQuestion",
        back_populates="curriculum_word",
        cascade="all, delete-orphan"
    )

    user_progress = relationship(
        "UserWordProgress",
        back_populates="curriculum_word"
    )
