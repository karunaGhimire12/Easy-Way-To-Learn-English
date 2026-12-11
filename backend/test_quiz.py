from app.database import SessionLocal
from app.models.curriculum import DailyCurriculum, DailyCurriculumWord
from app.models.quiz import DailyQuizQuestion
from app.models.vocabulary import Vocabulary
from app.daily_learning.seed_quiz import seed_daily_quiz

db = SessionLocal()

try:
    # Show available curriculum days
    days = db.query(DailyCurriculum).order_by(
        DailyCurriculum.day_number
    ).all()

    print("\nAvailable curriculum days:")

    for day in days:
        print(f"ID: {day.id} | Day: {day.day_number} | {day.title}")

    curriculum_id = int(input("\nEnter curriculum ID to test: "))
    curriculum_words = (
    db.query(DailyCurriculumWord)
    .filter(DailyCurriculumWord.curriculum_id == curriculum_id)
    .all()
)

    print(f"\nWords assigned to curriculum {curriculum_id}: {len(curriculum_words)}")

    for item in curriculum_words:
        print(f"- {item.vocabulary.word}")
    

    # Run the seed function
    seed_daily_quiz(db, curriculum_id)

    # Fetch and display the generated questions
    questions = (
        db.query(DailyQuizQuestion)
        .join(
            DailyCurriculumWord,
            DailyQuizQuestion.curriculum_word_id == DailyCurriculumWord.id
        )
        .filter(DailyCurriculumWord.curriculum_id == curriculum_id)
        .order_by(
            DailyQuizQuestion.curriculum_word_id,
            DailyQuizQuestion.position
        )
        .all()
    )

    print("\nGenerated quiz questions:")

    for question in questions:
        print(f"\nQuestion: {question.question_text}")
        print(f"Position: {question.position}")

        for option in question.options:
            correct = " (CORRECT)" if option.is_correct else ""
            print(f" - {option.option_text}{correct}")

    print(f"\nTotal questions: {len(questions)}")
    words = db.query(Vocabulary).all()

    print(f"\nTotal vocabulary words: {len(words)}")

    for word in words:
        print("-", word.word)

finally:
    db.close()