#backend/app/daily_learning/schemas.py 

from pydantic import BaseModel,ConfigDict
from typing import List,Optional
from datetime import datetime,date


from app.vocabulary.schemas import(
    VocabularyResponse
)

class DailyCurriculumResponse(BaseModel):
    id:int
    day_number:int
    title:str
    description:Optional[str]=None

    model_config=ConfigDict(from_attributes=True)


class DailyWordResponse(VocabularyResponse):
    pass


class DailyQuizAttemptCreate(BaseModel):
    curriculum_id:int
    quiz_data:date
    total_question:int

class DailyQuizAttemptResponse(BaseModel):
    id: int
    user_id: int
    curriculum_id: int
    quiz_date: date
    score: int
    total_questions: int
    is_completed: bool
    started_at: datetime
    completed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

