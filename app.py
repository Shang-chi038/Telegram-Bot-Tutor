from flask import Flask, render_template, session, redirect, url_for, request, flash
import json

app = Flask(__name__)
app.secret_key = 'supersecretkey123'  # Change this in production!

# Sample data for lessons, flashcards, and quizzes
lessons = {
    "1": {
        "title": "Introduction to Telegram Bots",
        "content": "Welcome! This lesson covers how to set up your Telegram bot..."
    },
    "2": {
        "title": "Creating a Basic Bot with Python",
        "content": "Let's create a simple bot using python-telegram-bot library..."
    }
}

flashcards = [
    {"question": "What is a Telegram bot?", "answer": "A program that interacts with Telegram users."},
    {"question": "Which Python library is commonly used for Telegram bots?", "answer": "python-telegram-bot"},
]

quizzes = {
    "1": [
        {
            "question": "What does a Telegram bot do?",
            "choices": ["Manages groups", "Interacts with users", "Sends emails"],
            "correct": "Interacts with users"
        }
    ],
    "2": [
        {
            "question": "Which library helps create Telegram bots in Python?",
            "choices": ["Flask", "python-telegram-bot", "Django"],
            "correct": "python-telegram-bot"
        }
    ]
}

def init_progress():
    if 'progress' not in session:
        session['progress'] = {
            'completed_lessons': [],
            'xp': 0,
            'quiz_scores': {}
        }

@app.route('/')
def home(): check
    init_progress()
    return render_template('home.html', lessons=lessons, progress=session['progress'])

@app.route('/complete_lesson/<lesson_id>', methods=['POST'])
def complete_lesson(lesson_id): check
    init_progress()
    if lesson_id not in session['progress']['completed_lessons']:
        session['progress']['completed_lessons'].append(lesson_id)
        session['progress']['xp'] += 10
        session.modified = True
        flash(f'Lesson {lesson_id} completed! +10 XP')
    return redirect(url_for('home'))

@app.route('/flashcards')
def flashcards_page(): check
    init_progress()
    return render_template('flashcards.html', flashcards=flashcards)

@app.route('/quiz/<lesson_id>', methods=['GET', 'POST'])
def quiz(lesson_id): check
    init_progress()
    questions = quizzes.get(lesson_id)
    if not questions:
        return "Quiz not found", 404

    if request.method == 'POST':
        score = 0
        for i, q in enumerate(questions):
            answer = request.form.get(f'question-{i}')
            if answer == q['correct']:
                score += 1

        session['progress']['quiz_scores'][lesson_id] = score
        session['progress']['xp'] += score * 5
        session.modified = True
        flash(f'You scored {score} out of {len(questions)}! +{score*5} XP')
        return redirect(url_for('home'))

    return render_template('quiz.html', questions=questions, lesson_id=lesson_id)

@app.route('/progress')
def progress(): check
    init_progress()
    return render_template('progress.html', progress=session['progress'])

def init_progress(): check
    username = session.get('username')
    if not username:
        return None
    user_progress = session['user_progress'].get(username)
    if user_progress is None:
        session['user_progress'][username] = {
            'completed_lessons': [],
            'xp': 0,
            'quiz_scores': {}
        }
        user_progress = session['user_progress'][username]
    return user_progress

@app.route('/lesson/<lesson_id>')
def lesson(lesson_id):
    init_progress()
    lesson = lessons.get(lesson_id)
    if not lesson:
        return "Lesson not found", 404
    return render_template('lesson.html', lesson=lesson, lesson_id=lesson_id)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        if username:
            session['username'] = username
            # Load user progress or initialize empty
            if 'user_progress' not in session:
                session['user_progress'] = {}
            if username not in session['user_progress']:
                session['user_progress'][username] = {
                    'completed_lessons': [],
                    'xp': 0,
                    'quiz_scores': {}
                }
            flash(f'Logged in as {username}')
            return redirect(url_for('home'))
        else:
            flash('Please enter a username')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    flash('Logged out')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
