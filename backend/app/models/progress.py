#backend/app/models/progress.py 

from ..database import Base
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship


# Overall user learning progress
class UserLearningProgress(Base):
    __tablename__ = "user_learning_progress"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    current_curriculum_id = Column(
        Integer,
        ForeignKey("daily_curriculum.id"),
        nullable=False
    )

    daily_word_goal = Column(Integer, default=5, nullable=False)
    completed_days = Column(Integer, default=0, nullable=False)
    completed_word_count = Column(Integer, default=0, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    last_completed_date = Column(Date, nullable=True)

    user = relationship(
        "User",
        back_populates="learning_progress"
    )

    current_curriculum = relationship(
        "DailyCurriculum",
        back_populates="user_progress"
    )


# Individual word progress for each user
class UserWordProgress(Base):
    __tablename__ = "user_word_progress"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "curriculum_word_id",
            name="uq_user_curriculum_word_progress"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    curriculum_word_id = Column(
        Integer,
        ForeignKey("daily_curriculum_words.id"),
        nullable=False
    )

    status = Column(
        String,
        default="pending",
        nullable=False
    )

    completed_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user = relationship(
        "User",
        back_populates="word_progress"
    )

    curriculum_word = relationship(
        "DailyCurriculumWord",
        back_populates="user_progress"
    )
