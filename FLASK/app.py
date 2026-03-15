import os
import json
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)

# --- СЕКРЕТНЫЕ НАСТРОЙКИ ---
app.secret_key = 'super-secret-key-123' # Нужен для работы сессий (чтобы браузер запомнил вход)
ADMIN_PASSWORD = '214451cod@100' # <-- ВОТ ТВОЙ ПАРОЛЬ ОТ АДМИНКИ. Поменяй его на свой!

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///course.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/video'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
db = SQLAlchemy(app)

# --- МОДЕЛЬ БАЗЫ ДАННЫХ ---
class Lesson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    duration = db.Column(db.String(100))
    description = db.Column(db.Text)
    video_path = db.Column(db.String(200))
    timecodes_json = db.Column(db.Text, default="[]")

with app.app_context():
    db.create_all()

# --- ГЛАВНАЯ СТРАНИЦА (ДЛЯ ВСЕХ) ---
@app.route('/')
def index():
    lessons = Lesson.query.all()
    for lesson in lessons:
        lesson.timecodes = json.loads(lesson.timecodes_json)
    return render_template('index.html', lessons=lessons)

# --- ВХОД В АДМИНКУ ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        else:
            error = 'Неверный пароль!'
    return render_template('login.html', error=error)

# --- ВЫХОД ---
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('index'))

# --- АДМИНКА (ТОЛЬКО ДЛЯ ТЕБЯ) ---
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    # Проверяем, введен ли пароль. Если нет - выкидываем на страницу входа
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form.get('title')
        duration = request.form.get('duration')
        description = request.form.get('description')
        timecodes_data = request.form.get('timecodes_hidden', '[]')
        
        video_file = request.files.get('video')
        video_path = ""

        if video_file and video_file.filename != '':
            filename = secure_filename(video_file.filename)
            video_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            video_path = f"static/video/{filename}"

        new_lesson = Lesson(
            title=title, duration=duration, description=description, 
            video_path=video_path, timecodes_json=timecodes_data
        )
        db.session.add(new_lesson)
        db.session.commit()
        return redirect(url_for('admin'))

    lessons = Lesson.query.all()
    return render_template('admin.html', lessons=lessons)

# --- УДАЛЕНИЕ УРОКА (ТОЛЬКО ДЛЯ ТЕБЯ) ---
@app.route('/delete/<int:id>')
def delete(id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))
        
    lesson = Lesson.query.get_or_404(id)
    # Удаляем физический файл видео, чтобы не засорял диск
    if lesson.video_path and os.path.exists(lesson.video_path):
        os.remove(lesson.video_path)
        
    db.session.delete(lesson)
    db.session.commit()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)