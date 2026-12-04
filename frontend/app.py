from flask import Flask, render_template, request, redirect, url_for
from backend.database import get_questions, select_categories, statistics_overall, truncate_history, create_flashcard, delete_flashcard, insert_history, get_all_questions
import random

app = Flask(__name__)

# home page route
@app.route('/', methods=['GET', 'POST'])
def home():
    
    # creating category list for dropdown menu
    # categories = []
    # for i in select_categories():
    #     categories.append(i)
        
    # select category
    if request.method == "POST":
        selected_category = request.form["category"]
        
        #If the selected category does not have a minimum of 4 questions, return to error page
        if len(get_questions(selected_category)) < 4:
            not_enough_questions = True
            return render_template('error.html',message="This category must contain at least 4 questions.", not_enough_questions=not_enough_questions)
        else:
            return redirect(url_for('study', category=selected_category))
    
    return render_template('homepage.html',
                           categories=select_categories())


# flashcard page route
@app.route('/study/<category>', methods=['GET', 'POST'])
def study(category):

    # filter through questions based on category
    questions = get_questions(category)

    question_index_number = 0
    result = None

    if request.method == "POST":
        if "reset_statistics" in request.form:
            truncate_history()

            total_attempts = 0
            questions_correct = 0
            questions_incorrect = 0
            accuracy = 0

            return render_template(
                'finished.html',
                category=category,
                total_attempts=total_attempts,
                questions_correct=questions_correct,
                questions_incorrect=questions_incorrect,
                accuracy=accuracy,
                reset_statistics=True
            )
        # the question that is currently on screen (comes from the hidden input in studypage.html)
        question_index_number = int(request.form["question_number_index"])

        # "answer" is the name of the answer buttons in studypage.html. This only exists if an answer button was clicked.
        if "answer" in request.form:
            user_answer = request.form["answer"]
            #correct or incorrect logic
            if user_answer == questions[question_index_number][2]:
                result = "Correct!"
                insert_history(questions[question_index_number][0], "Y")
            else:
                result = "Incorrect!"
                insert_history(questions[question_index_number][0], "N")

        # "next" is the name of the Next button in studypage.html. This only exists if the Next button was clicked.
        elif "next" in request.form:
            question_index_number += 1

    # no questions left, so the quiz is over
    if question_index_number >= len(questions):
        total_attempts, questions_correct, questions_incorrect, accuracy = statistics_overall()
        return render_template('finished.html',
                               category=category,
                               total_attempts=total_attempts,
                               questions_correct=questions_correct,
                               questions_incorrect=questions_incorrect,
                               accuracy=accuracy)
    
    current_question = questions[question_index_number]
    correct_answer = current_question[2]
    
    answer_choices = [] 

    #random incorrect answer
    incorrect_answers = []
    for q in questions:
        incorrect_answers.append(q[2])
    incorrect_answers.remove(correct_answer)
    
    #shuffle 3 incorrect answers
    shuffled_incorrect_answers = random.sample(incorrect_answers, k=3)
    
    #randomize order of correct and incorrect answers
    answer_choices = [correct_answer] + shuffled_incorrect_answers
    random.shuffle(answer_choices)
    
    return render_template('studypage.html',
                           questions=questions,
                           answer_choices=answer_choices,
                           result=result,
                           category=category,
                           question_index_number=question_index_number)

@app.route('/add_questions', methods=['GET','POST'])
def add_questions():
    
    message = None
    if request.method == 'POST':
        question = request.form['question']
        answer = request.form['answer']
        category = request.form['category']
        
        message = "Question added successfully!"
        create_flashcard(question, answer, category)
    return render_template('add_questions.html',
                           message=message)


@app.route('/remove_questions', methods=['GET', 'POST'])
def remove_questions():

    message = None
    if request.method == 'POST':
        question_id = request.form['question_id']
        delete_flashcard(question_id)
        message = "Question removed successfully!"

    return render_template(
        'remove_questions.html',
        message=message,
        questions=get_all_questions()
    )


if __name__ == '__main__':
    app.run(debug=True)
    
    
    
    
# cd "C:\Users\brian\OneDrive\Documents\GitHub\Flashcard Project"
# .\venv\Scripts\activate
# python -m frontend.app