from sqlalchemy.orm import Session 
from app.models import(
    Vocabulary,
    DailyCurriculum,
    DailyCurriculumWord
)

def create_curriculum_days(db:Session):
    #create daily curriculum and assign vocabular words 
    #Get all existing vocabulary words 
    vocabulary_words=(
        db.query(Vocabulary)
        .order_by(Vocabulary.id)
        .all()
    )

    if not vocabulary_words:
        print("NO vocabular words found.")
        return
    existing_curriculum=db.query("DailyCurriculum").first()

    if existing_curriculum:
        print("Curriculum already exists.Skipping setup")
        return
    
    print(f"Total vocabulary words:{len(Vocabulary)}")

    words_per_day=10
    #divide vocabulary into groups of 10
    for index in range(0,len(vocabulary_words),words_per_day):
        day_words=vocabulary_words[index:index+words_per_day]
        day_number=(index//words_per_day)+1

        curriculum=DailyCurriculum(
            day_number=day_number,
            title=f"Day{day_number}",
            description=f"Learn{len(day_words)} new vocabulary words."
        )

        db.add(curriculum)
        db.flush()
        for position,word in enumerate(day_words,start=1):
            curriculum_word=DailyCurriculumWord(
                curriculum_id=curriculum.id,
            vocabulary_id=word.id,
            position=position
            )

            db.add(curriculum_word)
            db.commit()
            print("Curriculum setup completed successfully!")





        print(f"Created Day {day_number}")

