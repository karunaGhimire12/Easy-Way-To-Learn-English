#backend/app/models/vocabulary.py 


from ..database import Base

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey
)

from sqlalchemy.sql import func
from sqlalchemy.orm import relationship


class Vocabulary(Base):
    __tablename__ = "vocabulary"

    id = Column(Integer, primary_key=True, index=True)

    word = Column(
        String,
        unique=True,
        index=True,
        nullable=False
    )

    level = Column(
        String,
        default="Beginner",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    definitions = relationship(
        "VocabularyDefinition",
        back_populates="vocabulary",
        cascade="all, delete-orphan"
    )

    pronunciations = relationship(
        "VocabularyPronunciation",
        back_populates="vocabulary",
        cascade="all, delete-orphan"
    )

    relations = relationship(
        "VocabularyRelation",
        back_populates="vocabulary",
        cascade="all, delete-orphan"
    )

    curriculum_entries = relationship(
        "DailyCurriculumWord",
        back_populates="vocabulary"
    )


class VocabularyDefinition(Base):
    __tablename__ = "vocabulary_definitions"

    id = Column(Integer, primary_key=True, index=True)

    vocabulary_id = Column(
        Integer,
        ForeignKey("vocabulary.id"),
        nullable=False
    )

    part_of_speech = Column(String, nullable=True)

    definition = Column(String, nullable=False)

    example_sentence = Column(String, nullable=True)

    vocabulary = relationship(
        "Vocabulary",
        back_populates="definitions"
    )


class VocabularyPronunciation(Base):
    __tablename__ = "vocabulary_pronunciations"

    id = Column(Integer, primary_key=True, index=True)

    vocabulary_id = Column(
        Integer,
        ForeignKey("vocabulary.id"),
        nullable=False
    )

    ipa = Column(String, nullable=True)

    pronunciation_guide = Column(String, nullable=True)

    audio_url = Column(String, nullable=True)

    accent = Column(String, nullable=True)

    audio_source_url = Column(String, nullable=True)

    audio_license_name = Column(String, nullable=True)

    audio_license_url = Column(String, nullable=True)

    vocabulary = relationship(
        "Vocabulary",
        back_populates="pronunciations"
    )


class VocabularyRelation(Base):
    __tablename__ = "vocabulary_relations"

    id = Column(Integer, primary_key=True, index=True)

    vocabulary_id = Column(
        Integer,
        ForeignKey("vocabulary.id"),
        nullable=False
    )

    related_word = Column(String, nullable=False)

    relation_type = Column(String, nullable=False)

    vocabulary = relationship(
        "Vocabulary",
        back_populates="relations"
    )
