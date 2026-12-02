#backend/app/vocabulary/service.py

#handles database operations and coordinates the vocabular workflow.
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.vocabulary.dictionary_api import fetch_word_from_api
from app.vocabulary.helpers import process_word_data,suggest_similar_words

from app.models import (
    Vocabulary,
    VocabularyDefinition,
    VocabularyPronunciation,
    VocabularyRelation
)

def get_word_from_db(db:Session,search_word:str):
    word=search_word.strip().lower()

    existing_word=db.query(Vocabulary).filter(
       func.lower( Vocabulary.word)==word
    ).first()

    return existing_word


def save_word_to_db(db:Session,processed_data:dict):
    word = processed_data["word"].strip().lower()

    existing_word = db.query(Vocabulary).filter(
        Vocabulary.word == word
    ).first()

    if existing_word:
        return existing_word

    vocabulary=Vocabulary(
        word=processed_data["word"]
    )

    vocabulary.definitions = [
    VocabularyDefinition(**definition)
    for definition in processed_data["definitions"]
    ] 

    vocabulary.pronunciations = [
    VocabularyPronunciation(**pronunciation)
    for pronunciation in processed_data["pronunciations"]
    ]

    vocabulary.relations = [
    VocabularyRelation(**relation)
    for relation in processed_data["relations"]
    ]

    db.add(vocabulary)
    db.commit()
    db.refresh(vocabulary)
    
    return vocabulary


async def search_word(db:Session,search_word:str):
    #clean the searched data 
    search_word=search_word.strip().lower()
    #check for word existence in database
    existing_word=get_word_from_db(db,search_word)


    if existing_word:
        return {
            "message": "Word found",
            "vocabulary": existing_word,
            "suggestions": []
        }

    #Search for exact word in dictionary_api if it is not exist in database

    try:
        api_data = await fetch_word_from_api(search_word)

        if not api_data:
            available_words = [
                item[0]
                for item in db.query(Vocabulary.word).all()
            ]

            suggestions = suggest_similar_words(
                search_word,
                available_words
            )

            return {
                "message": "Word not found",
                "vocabulary": None,
                "suggestions":suggestions
            }

    except Exception as error:
        
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )
    
    #Extract and organize API data 
    processed_data = process_word_data(api_data)

    if not processed_data:
         return {
        "message": "Word data could not be processed",
        "vocabulary": None,
        "suggestions": []
    }

    #Save the processed data into SQLite 
    saved_word=save_word_to_db(db,processed_data)


    return {
        "message": "Word found",
        "vocabulary": saved_word,
        "suggestions": []
    }




    

