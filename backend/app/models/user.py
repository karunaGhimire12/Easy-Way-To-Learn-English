#backend\app\models\user.py

from ..database import Base

from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime
)

from sqlalchemy.sql import func
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)

    email = Column(String, unique=True, index=True, nullable=False)

    password_hash = Column(String, nullable=True)

    auth_provider = Column(String, default="local", nullable=False)

    google_id = Column(String, unique=True, nullable=True)

    level = Column(String, default="Beginner", nullable=False)

    xp = Column(Integer, default=0, nullable=False)

    streak = Column(Integer, default=0, nullable=False)

    streak_freeze_available = Column(Integer, default=1, nullable=False)

    last_activity_date = Column(Date, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True
    )

    # One user has one learning progress record
    learning_progress = relationship(
        "UserLearningProgress",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    # One user can have many learning sessions
    learning_sessions = relationship(
        "DailyLearningSession",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    # One user can have many word progress records
    word_progress = relationship(
        "UserWordProgress",
        back_populates="user",
        cascade="all, delete-orphan"
    )


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    id = Column(Integer, primary_key=True, index=True)

    jti = Column(String, unique=True, index=True, nullable=False)

    expires_at = Column(DateTime(timezone=True), nullable=False)

    revoked_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
