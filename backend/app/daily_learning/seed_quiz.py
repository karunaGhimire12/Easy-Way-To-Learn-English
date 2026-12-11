
import random
import re

from sqlalchemy.orm import Session, joinedload

from app.models import (DailyCurriculumWord,
                        Vocabulary,
                        DailyQuizQuestion,
                        DailyQuizOption
)




def create_options(correct_answer, other_answers):
    """
    Create four options:
    one correct answer and three incorrect answers.
    """

    # Remove duplicate answers and the correct answer.
    distractors = list({
        answer for answer in other_answers
        if answer and answer != correct_answer
    })

    # We need exactly three incorrect options.
    if len(distractors) < 3:
        return None

    selected_distractors = random.sample(distractors, 3)

    options = selected_distractors + [correct_answer]

    random.shuffle(options)

    return [
        DailyQuizOption(
            option_text=option,
            is_correct=(option == correct_answer)
        )
        for option in options
    ]


def create_meaning_question(curriculum_word, other_words):
    """Create an MCQ that tests the meaning of a word."""

    vocabulary = curriculum_word.vocabulary

    if not vocabulary.definitions:
        return None

    correct_answer = vocabulary.definitions[0].definition

    other_answers = [
        definition.definition
        for other_word in other_words
        if other_word.id != curriculum_word.id
        for definition in other_word.vocabulary.definitions
    ]

    options = create_options(correct_answer, other_answers)

    if options is None:
        return None

    return DailyQuizQuestion(
        curriculum_word_id=curriculum_word.id,
        question_text=f"What does '{vocabulary.word}' mean?",
        question_type="multiple_choice",
        explanation=correct_answer,
        position=1,
        options=options
    )


def create_sentence_question(curriculum_word, other_words):
    """Create an MCQ that tests word usage in a sentence."""

    vocabulary = curriculum_word.vocabulary

    example = next(
        (
            definition.example_sentence
            for definition in vocabulary.definitions
            if definition.example_sentence
        ),
        None
    )

    if not example:
        return None

    # Replace the target word with a blank.
    pattern = re.compile(
        rf"\b{re.escape(vocabulary.word)}\b",
        re.IGNORECASE
    )

    if not pattern.search(example):
        return None

    sentence = pattern.sub("_____", example, count=1)

    other_answers = [
        other_word.vocabulary.word
        for other_word in other_words
        if other_word.id != curriculum_word.id
    ]

    options = create_options(vocabulary.word, other_answers)

    if options is None:
        return None

    return DailyQuizQuestion(
        curriculum_word_id=curriculum_word.id,
        question_text=f"Choose the correct word to complete the sentence:\n{sentence}",
        question_type="multiple_choice",
        explanation=f"The correct word is '{vocabulary.word}'.",
        position=2,
        options=options
    )


def seed_daily_quiz(db: Session, curriculum_id: int):
    """
    Create quiz questions for all words assigned to a curriculum day.
    Existing questions are not duplicated.
    """

    curriculum_words = (
        db.query(DailyCurriculumWord)
        .options(
            joinedload(DailyCurriculumWord.vocabulary)
            .joinedload(Vocabulary.definitions)
        )
        .filter(
            DailyCurriculumWord.curriculum_id == curriculum_id
        )
        .all()
    )

    if not curriculum_words:
        print("No vocabulary words found for this curriculum.")
        return

    created_count = 0

    try:
        for curriculum_word in curriculum_words:

            existing_positions = {
                question.position
                for question in db.query(DailyQuizQuestion)
                .filter(
                    DailyQuizQuestion.curriculum_word_id
                    == curriculum_word.id
                )
                .all()
            }

            if 1 in existing_positions and 2 in existing_positions:
                continue

            if 1 not in existing_positions:
                question = create_meaning_question(
                    curriculum_word,
                    curriculum_words
                )

                if question:
                    db.add(question)
                    created_count += 1

            if 2 not in existing_positions:
                question = create_sentence_question(
                    curriculum_word,
                    curriculum_words
                )

                if question:
                    db.add(question)
                    created_count += 1

        db.commit()

        print(f"Successfully created {created_count} quiz questions.")

    except Exception:
        db.rollback()
        raise
