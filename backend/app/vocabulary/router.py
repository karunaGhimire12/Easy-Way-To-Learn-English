from fastapi import APIRouter,Depends,HTTPException
from  sqlalchemy.orm import Session

from app.database import get_db
from app.models import Vocabulary 
from app.vocabulary.service import search_word
from app.vocabulary.schemas import VocabularySearchResponse


router=APIRouter(
    prefix="/vocabulary",
    tags=["Vocabulary"]
)


@router.get("/")
def vocabulary_home():
    return {
        "message":"Vocabulary router is working now ! "
}


@router.get("/{word}",response_model=VocabularySearchResponse)
async def search_vocabulary(
    word:str,
    db:Session=Depends(get_db)
):
    result=await search_word(db,word)

    return result 

   
