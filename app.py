from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from database import db
import os
from datetime import datetime

# Конфигурация БД
DB_CONFIG = {
    'DB_HOST': 'localhost',
    'DB_PORT': '5432',
    'DB_NAME': 'deanery_db_new',
    'DB_USER': 'postgres',
    'DB_PASSWORD': '123',
    'SECRET_KEY': 'your-secret-key-here'
}

# Устанавливаем переменные окружения
for key, value in DB_CONFIG.items():
    os.environ[key] = value

app = Flask(__name__)
app.secret_key = DB_CONFIG['SECRET_KEY']

# Данные для входа декана (в реальном проекте хранить в БД)
DEAN_CREDENTIALS = {
    'dean': 'dean123',  # логин: пароль
    'admin': 'admin123'
}

@app.context_processor
def utility_processor():
    from datetime import datetime
    return {
        'now': datetime.now
    }

# Контекстный процессор для проверки авторизации
@app.context_processor
def inject_user_status():
    return {
        'is_authenticated': session.get('is_authenticated', False),
        'dean_name': session.get('dean_name', '')
    }

# Декоратор для проверки авторизации
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_authenticated'):
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Страница входа
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if username in DEAN_CREDENTIALS and DEAN_CREDENTIALS[username] == password:
            session['is_authenticated'] = True
            session['dean_name'] = username.capitalize()
            session['login_time'] = str(datetime.now())
            return redirect(url_for('index'))
        else:
            error = 'Неверный логин или пароль'
    
    return render_template('login.html', error=error)

# Выход из системы
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Главная страница
@app.route('/')
@login_required
def index():
    stats = db.get_stats()
    return render_template('index.html', stats=stats)

# API для получения данных
@app.route('/api/stats')
def get_stats():
    return jsonify(db.get_stats())

@app.route('/api/students')
def get_students():
    students = db.get_students()
    print("DEBUG: get_students called, use_mock =", db.use_mock)
    print("DEBUG: returning", len(students), "students")
    return jsonify(students)

@app.route('/api/groups')
def get_groups():
    groups = db.get_groups()
    return jsonify(groups)

@app.route('/api/teachers')
def get_teachers():
    teachers = db.get_teachers()
    return jsonify(teachers)

@app.route('/api/disciplines')
def get_disciplines():
    disciplines = db.get_disciplines()
    return jsonify(disciplines)

@app.route('/api/grades')
def get_grades():
    grades = db.get_grades()
    return jsonify(grades)

# API для проверки статуса БД
@app.route('/api/db-status')
def db_status():
    return jsonify({
        'use_mock': db.use_mock,
        'connection_pool': db.connection_pool is not None
    })

# API для добавления данных
@app.route('/api/students', methods=['POST'])
def add_student():
    print("DEBUG: add_student called with data =", request.json)
    data = request.json
    result = db.add_student(data)
    print("DEBUG: add_student result =", result)
    print("DEBUG: db.use_mock after add =", db.use_mock)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True, 'id': result.get('id')})

# API для обновления студента
@app.route('/api/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    data = request.json
    result = db.update_student(student_id, data)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True})

@app.route('/api/groups', methods=['POST'])
def add_group():
    data = request.json
    result = db.add_group(data)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True, 'id': result['id']})

@app.route('/api/teachers', methods=['POST'])
def add_teacher():
    data = request.json
    result = db.add_teacher(data)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True, 'id': result['id']})

@app.route('/api/disciplines', methods=['POST'])
def add_discipline():
    data = request.json
    result = db.add_discipline(data)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True, 'id': result['id']})

@app.route('/api/grades', methods=['POST'])
def add_grade():
    data = request.json
    result = db.add_grade(data)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True, 'id': result['id']})

# API для удаления данных
@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    result = db.delete_student(student_id)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True})

@app.route('/api/groups/<int:group_id>', methods=['DELETE'])
def delete_group(group_id):
    result = db.delete_group(group_id)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True})

@app.route('/api/teachers/<int:teacher_id>', methods=['DELETE'])
def delete_teacher(teacher_id):
    result = db.delete_teacher(teacher_id)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True})

@app.route('/api/disciplines/<int:discipline_id>', methods=['DELETE'])
def delete_discipline(discipline_id):
    result = db.delete_discipline(discipline_id)
    if 'error' in result:
        return jsonify({'error': result['error']}), 400
    return jsonify({'success': True})

# API для отчётов
@app.route('/api/reports/group/<int:group_id>')
def get_group_report(group_id):
    report = db.get_group_report(group_id)
    return jsonify(report)

@app.route('/api/reports/discipline/<int:discipline_id>')
def get_discipline_report(discipline_id):
    report = db.get_discipline_report(discipline_id)
    return jsonify(report)

@app.route('/api/reports/debts')
def get_debts_report():
    report = db.get_debts_report()
    return jsonify(report)

# Страницы разделов
@app.route('/students')
@login_required
def students_page():
    return render_template('students.html')

@app.route('/groups')
@login_required
def groups_page():
    return render_template('groups.html')

@app.route('/teachers')
@login_required
def teachers_page():
    return render_template('teachers.html')

@app.route('/disciplines')
@login_required
def disciplines_page():
    return render_template('disciplines.html')

@app.route('/grades')
@login_required
def grades_page():
    return render_template('grades.html')

@app.route('/reports')
@login_required
def reports_page():
    return render_template('reports.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
