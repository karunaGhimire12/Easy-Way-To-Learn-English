from sqlalchemy import Column,Integer,Date,String,DateTime,ForeignKey,UniqueConstraint,Boolean
from sqlalchemy.sql import func
from .database import Base 
from sqlalchemy.orm import relationship 


class User(Base):
    __tablename__="users"

    id=Column(Integer,primary_key=True,index=True )
    name=Column(String,nullable=False)
    email=Column(String,unique=True,index=True,nullable=False)

    password_hash=Column(String,nullable=True)

    auth_provider=Column(String,default="local",nullable=False)
    google_id=Column(String,unique=True,nullable=True)

    level=Column(String,default="Beginner",nullable=False)
    xp=Column(Integer,default=0,nullable=False)
    streak=Column(Integer,default=0,nullable=False)
    streak_freeze_available=Column(Integer,default=1,nullable=False)
    last_activity_date=Column(Date,nullable=True)

    created_at=Column(DateTime(timezone=True),server_default=func.now())

    updated_at=Column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True
    )



    learning_progress=relationship("UserLearningProgress",
                                   back_populates="user",
                                   uselist=False,
                                   cascade="all, delete-orphan"
                                   )


class RevokedToken(Base):
    __tablename__="revoked_tokens"

    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String, unique=True, index=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

class Vocabulary(Base):
    __tablename__="vocabulary"

    id=Column(Integer,primary_key=True,index=True)
    word=Column(String,unique=True,index=True,nullable=False)
    level=Column(String,default="Beginner")
    created_at=Column(DateTime(timezone=True),server_default=func.now())


    definitions=relationship(
        "VocabularyDefinition",
        back_populates="vocabulary",
        cascade="all, delete-orphan"
    )


    pronunciations=relationship(
        "VocabularyPronunciation",
        back_populates="vocabulary",
        cascade="all, delete-orphan"
    )


    relations = relationship(
    "VocabularyRelation",
    back_populates="vocabulary",
    cascade="all, delete-orphan"
    )

    curriculum_entries=relationship(
        "DailyCurriculumWord",
        back_populates="vocabulary"
    )


#Vocabulary Definition Model

class VocabularyDefinition(Base):
    __tablename__ = "vocabulary_definitions"

    id = Column(Integer, primary_key=True, index=True)

    vocabulary_id = Column(Integer, ForeignKey("vocabulary.id"), nullable=False)
    part_of_speech = Column(String, nullable=True)
    definition = Column(String, nullable=False)
    example_sentence = Column(String, nullable=True)

    vocabulary=relationship(
        "Vocabulary",
        back_populates="definitions"
    )


# Vocabulary Pronunciation Model

class VocabularyPronunciation(Base):
    __tablename__ = "vocabulary_pronunciations"

    id = Column(Integer, primary_key=True, index=True)

    vocabulary_id = Column(Integer, ForeignKey("vocabulary.id"), nullable=False)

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

    
# Vocabulary Relation Model

class VocabularyRelation(Base):
    __tablename__ = "vocabulary_relations"

    id = Column(Integer, primary_key=True, index=True)

    vocabulary_id = Column(Integer, ForeignKey("vocabulary.id"), nullable=False)

    related_word = Column(String, nullable=False)
    relation_type = Column(String, nullable=False)



    vocabulary=relationship(
        "Vocabulary",
        back_populates="relations"
    )


#model for daily-learning and tracking of learning progress(curriculum model)

class DailyCurriculum(Base):
    __tablename__="daily_curriculum"

    id=Column(Integer,primary_key=True,index=True)
    day_number=Column(Integer,unique=True,index=True,nullable=False)
    title=Column(String,nullable=False)
    description=Column(String,nullable=True)

    created_at=Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user_progress=relationship(
        "UserLearningProgress",
        back_populates="current_curriculum"
    )

    curriculum_words=relationship(
        "DailyCurriculumWord",
        back_populates="curriculum",
        cascade="all,delete-orphan"
    )


class DailyCurriculumWord(Base):
    __tablename__="daily_curriculum_words"

    __table_args=(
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

    id=Column(Integer,index=True,primary_key=True)

    curriculum_id=Column(Integer,ForeignKey("daily_curriculum.id"),nullable=False
)

    vocabulary_id=Column(Integer,
                         ForeignKey("vocabulary.id"),
                         nullable=False)

    position=Column(Integer,nullable=False)

    curriculum=relationship(
        "DailyCurriculum",
        back_populates="curriculum_words"
    )

    vocabulary=relationship(
        "Vocabulary",
        back_populates="curriculum_entries"
    )


#User learning progress model 
class UserLearningProgress(Base):
    __tablename__="user_learning_progress"

    id=Column(Integer,primary_key=True,index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    current_curriculum_id=Column(
        Integer,
        ForeignKey("daily_curriculum.id"),
        nullable=False
    )
    daily_word_goal=Column(Integer,default=5,nullable=False)
    completed_days = Column(Integer, default=0, nullable=False)
    completed_word_count=Column(Integer,default=0,nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    last_completed_date = Column(
    Date,
    nullable=True
 )

    user=relationship(
        "User",
        back_populates="learning_progress"
    )

    current_curriculum=relationship(
        "DailyCurriculum",
        back_populates="user_progress"
    )



class DailyQuizAttempt(Base):
    __tablename__ = "daily_quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    curriculum_id = Column(
        Integer,
        ForeignKey("daily_curriculum.id"),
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


class DailyQuizQuestion(Base):
    __tablename__ = "daily_quiz_questions"
    __table_args__=(
        UniqueConstraint(
            "curriculum_id",
            "position",
            name="uq_quiz_curriculum_position"
        ),
    )
    id = Column(Integer, primary_key=True, index=True)

    curriculum_id = Column(
        Integer,
        ForeignKey("daily_curriculum.id"),
        nullable=False
    )

    question_text = Column(String, nullable=False)

    question_type = Column(
        String,
        nullable=False
    )

    explanation = Column(String, nullable=True)

    position = Column(Integer, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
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


class DailyQuizAcceptedAnswer(Base):
    __tablename__ = "daily_quiz_accepted_answers"

    id = Column(Integer, primary_key=True, index=True)

    question_id = Column(
        Integer,
        ForeignKey("daily_quiz_questions.id"),
        nullable=False
    )

    accepted_answer = Column(
        String,
        nullable=False
    )




class DailyQuizAnswer(Base):
    __tablename__ = "daily_quiz_answers"

    __table_args__=(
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

    submitted_answer = Column(
        String,
        nullable=True
    )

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
