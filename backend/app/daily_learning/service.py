from sqlalchemy.orm import Session 
from datetime import date ,datetime,timezone,timedelta
from app.models import (DailyCurriculum,
                        DailyCurriculumWord,
                        DailyQuizQuestion,
                        DailyQuizAttempt,
                        DailyQuizOption,
                        DailyQuizAcceptedAnswer,
                        DailyQuizAnswer,
                        User,
                        UserLearningProgress
                        )
from typing import Optional

#User learning progress retriving using user id 

def get_user_learning_progress(db:Session,user_id:int):
    progress=(
        db.query(UserLearningProgress)
        .filter(UserLearningProgress.user_id==user_id)
        .first()
    )

    return progress


#Retrive the current lesson
def get_current_curriculum(db:Session,user_id:int):
    progress=get_user_learning_progress(db,user_id)

    if progress is None:
        return None 


    curriculum=(
        db.query(DailyCurriculum)
        .filter(DailyCurriculum.id==progress.current_curriculum_id)
        .first()
    )


    return curriculum 


#Get curriculum word for day wise study plan 

def get_curriculum_word(db:Session,
                        curriculum_id:int,
                        word_goal:int,
                        completed_word_count:int
                        ):


    curriculum_words=(
        db.query(DailyCurriculumWord)
        .filter(
            DailyCurriculumWord.curriculum_id==curriculum_id
        )
        .order_by(DailyCurriculumWord.position)
        .offset(completed_word_count)
        .limit(word_goal)
        .all()
    )



    return [item.vocabulary for item in curriculum_words]


#Updates completed word progress

def update_complete_word_count(
        db:Session,
        progress:UserLearningProgress,
        words_completed:int
):
    progress.completed_word_count+=words_completed

    db.commit()
    db.refresh(progress)

    return progress

#Handle lesson completion(checking whether completed all the words assiged to the current curriculum or not )

def is_curriculum_completed(
        db:Session,
        progress:UserLearningProgress
):
    total_words=(
        db.query(DailyCurriculumWord)
        .filter(
            DailyCurriculumWord.curriculum_id
            ==progress.current_curriculum_id
        )
        .count()
    )

    return progress.completed_word_count >= total_words

#daily quiz  creation

def create_quiz_attempt(
    db: Session,
    user:User,
    curriculum_id: int,
):
    #check user's Learning progress
    progress=UserLearningProgress(db,user.id)

    if not progress:
        raise ValueError("Learning progress not found.")

    #Check whether this is the user's current curriculum 
    if progress.current_curriculum_id!=curriculum_id:
        raise ValueError("This is not your current curriculum")

    #check daily word completion
    if progress.completed_word_count<progress.daily_word_goal:
        raise ValueError("Please complete your daily words before starting the quiz.")
    
    #count available quiz questions
    total_questions=(
        db.query(DailyQuizQuestion)
        .filter(
            DailyQuizQuestion.curriculum_id==curriculum_id
        )
        .count()
    )

    if total_questions==0:
        raise ValueError("No quiz questions available  for this curriculum.")

    #create a new quiz attempt

    attempt = DailyQuizAttempt(
        user_id=user.id,
        curriculum_id=curriculum_id,
        quiz_date=date.today(),
        score=0,
        total_questions=total_questions,
        is_completed=False
    )

#Save the attempt 
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return attempt


def submit_quiz_answer(
    db: Session,
    user: User,
    attempt_id: int,
    question_id: int,
    selected_option_id: Optional[int] = None,
    submitted_answer: Optional[str] = None
):
    try:
        # Step 1: Find the quiz attempt belonging to this user
        attempt = (
            db.query(DailyQuizAttempt)
            .filter(
                DailyQuizAttempt.id == attempt_id,
                DailyQuizAttempt.user_id == user.id
            )
            .first()
        )

        if not attempt:
            raise ValueError("Quiz attempt not found.")

        if attempt.is_completed:
            raise ValueError("This quiz has already been completed.")

        # Step 2: Find the question belonging to this quiz
        question = (
            db.query(DailyQuizQuestion)
            .filter(
                DailyQuizQuestion.id == question_id,
                DailyQuizQuestion.curriculum_id == attempt.curriculum_id
            )
            .first()
        )

        if not question:
            raise ValueError("Question not found in this quiz.")

        # Step 3: Find an existing answer record
        existing_answer = (
            db.query(DailyQuizAnswer)
            .filter(
                DailyQuizAnswer.attempt_id == attempt.id,
                DailyQuizAnswer.question_id == question.id
            )
            .first()
        )

        if existing_answer and existing_answer.is_correct:
            raise ValueError(
                "You have already answered this question correctly."
            )

        # Step 4: Validate answer type
        if question.question_type == "mcq":

            if selected_option_id is None:
                raise ValueError("Please select an option.")

            if submitted_answer is not None:
                raise ValueError("MCQ questions require an option, not text.")

        elif question.question_type == "fill_blank":

            if not submitted_answer or not submitted_answer.strip():
                raise ValueError("Please enter your answer.")

            if selected_option_id is not None:
                raise ValueError(
                    "Fill-in-the-blank questions require text, not an option."
                )

        else:
            raise ValueError("Unsupported question type.")

        # Step 5: Check whether the answer is correct
        if question.question_type == "mcq":

            option = (
                db.query(DailyQuizOption)
                .filter(
                    DailyQuizOption.id == selected_option_id,
                    DailyQuizOption.question_id == question.id
                )
                .first()
            )

            if not option:
                raise ValueError("Invalid option selected.")

            is_correct = option.is_correct

        else:
            accepted_answers = (
                db.query(DailyQuizAcceptedAnswer)
                .filter(
                    DailyQuizAcceptedAnswer.question_id == question.id
                )
                .all()
            )

            user_answer = submitted_answer.strip().casefold()

            is_correct = any(
                user_answer == answer.accepted_answer.strip().casefold()
                for answer in accepted_answers
            )

        # Step 6: Create or update the answer record
        answer = existing_answer

        if not answer:
            answer = DailyQuizAnswer(
                attempt_id=attempt.id,
                question_id=question.id,
                attempt_count=1
            )
            db.add(answer)

        else:
            answer.attempt_count += 1

        answer.is_correct = is_correct
        answer.selected_option_id = selected_option_id
        answer.submitted_answer = submitted_answer

        # Step 7: Calculate and award XP only once
        xp_earned = 0

        if is_correct and answer.xp_earned == 0:

            if answer.attempt_count == 1:
                xp_earned = 10
            else:
                xp_earned = 5

            answer.xp_earned = xp_earned
            user.xp += xp_earned

        # Step 8: Save changes
        db.commit()
        db.refresh(answer)
        db.refresh(user)

        # Step 9: Return answer feedback
        return {
            "question_id": question.id,
            "is_correct": answer.is_correct,
            "attempt_count": answer.attempt_count,
            "xp_earned": xp_earned,
            "total_xp": user.xp,
            "explanation": question.explanation
        }

    except Exception:
        db.rollback()
        raise


    
#checking whether user complete quiz questions or not 
def complete_quiz_attempt(
        db:Session,
        attempt:DailyQuizAttempt,
        score:int
):
    if attempt.is_completed:
        return attempt 

    attempt.score=score
    attempt.is_completed=True
    attempt.completed_at=datetime.now(timezone.utc)

    db.commit()
    db.refresh(attempt)

    return attempt




def complete_daily_learning(
    db: Session,
    user: User,
    progress: UserLearningProgress,
    attempt: DailyQuizAttempt
):
    today = date.today()

    # Check whether the quiz is completed
    if not attempt.is_completed:
        raise ValueError("Complete the quiz first.")

    #Check whether this attempt belongs to this user
    if attempt.user_id != user.id:
        raise ValueError("This quiz attempt does not belong to this user.")

    # Check whether the quiz belongs to the current curriculum
    if attempt.curriculum_id != progress.current_curriculum_id:
        raise ValueError("Invalid curriculum for this quiz.")

    # Prevent multiple streak rewards on the same day
    if progress.last_completed_date == today:
        return progress

    # Check the last completion date
    last_date = progress.last_completed_date

    if last_date is None:
        user.streak = 1

    else:
        missed_days = (today - last_date).days - 1

        if missed_days == 0:
            user.streak += 1

        elif missed_days == 1:
            if user.streak_freeze_available > 0:
                user.streak_freeze_available -= 1
                user.streak += 1
            else:
                user.streak = 1

        else:
            user.streak = 1
 

    #  Save daily completion
    progress.completed_days += 1
    progress.last_completed_date = today
    user.last_activity_date = today

    db.commit()
    db.refresh(progress)
    db.refresh(user)

    return progress


#Quiz question ,option and score managing 

def get_quiz_questions(
        db:Session,
        curriculum_id:int
):
    questions=(
        db.query(DailyQuizQuestion)
        .filter(
            DailyQuizQuestion.curriculum_id==curriculum_id
        )
        .order_by(DailyQuizQuestion.position)
        .all()
    )

    if not questions:
        return []

    quiz_data=[]

    for question in questions:
        options=(
            db.query(DailyQuizOption)
            .filter(
                DailyQuizOption.question_id==question.id
            )
            .all()
        )

        #prepare the question data without exposing answer

        question_data={
            "id":question.id,
            "question_text":question.question_text,
            "question_type":question.question_type,
            "options":[]
        }

        for option in options:
            question_data["options"].append({
                "id":option.id,
                "option_text":option.option_text
            })
        quiz_data.append(question_data)
    return quiz_data

def create_quiz_attempt(
        db:Session,
        user:User,
        curriculum_id:int
):
    progress=get_user_learning_progress(db,user.id)

    if not progress:
        raise ValueError("Learning progress not found")

    