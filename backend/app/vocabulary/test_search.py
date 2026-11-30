import asyncio
from app.database import SessionLocal
from app.vocabulary.service import search_word

async def main():
    db = SessionLocal()

    try:
        result = await search_word(db, "compensation")

        if result:
            print("Found:", result.word)
            print("Definitions:", len(result.definitions))
            print("Pronunciations:", len(result.pronunciations))
            print("Relations:", len(result.relations))
        else:
            print("Word not found")

    finally:
        db.close()


asyncio.run(main())