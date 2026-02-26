import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime

# Настройки подключения к БД
DB_CONFIG = {
    'host': 'localhost',
    'port': '5432',
    'database': 'deanery_db_new',
    'user': 'postgres',
    'password': '123'
}

class Database:
    def __init__(self):
        self.connection_pool = None
        self.use_mock = True  # Flag to use mock data
        self.mock_data = self._init_mock_data()
        
        # Try to connect to PostgreSQL
        try:
            print("Попытка подключения к PostgreSQL...")
            self.init_connection_pool()
            
            if self.connection_pool:
                # Проверяем подключение
                test_conn = self.get_connection()
                if test_conn:
                    test_cursor = test_conn.cursor()
                    test_cursor.execute("SELECT 1")
                    test_cursor.close()
                    self.return_connection(test_conn)
                    
                    self.use_mock = False
                    print("✅ Подключение к PostgreSQL успешно установлено!")
                    
                    # Создаем таблицы и добавляем данные
                    self.init_database()
                else:
                    print("⚠️ Не удалось получить соединение")
        except Exception as e:
            print(f"⚠️ PostgreSQL недоступен: {e}")
            print(f"   Используются тестовые данные (данные не будут сохраняться!)")
            self.use_mock = True

    def init_connection_pool(self):
        """Инициализация пула соединений с БД"""
        try:
            self.connection_pool = psycopg2.pool.SimpleConnectionPool(
                1, 20,
                host=DB_CONFIG['host'],
                port=DB_CONFIG['port'],
                database=DB_CONFIG['database'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password']
            )
            print("Пул соединений создан")
        except Exception as e:
            print(f"❌ Ошибка создания пула: {e}")
            self.connection_pool = None

    def get_connection(self):
        """Получение соединения из пула"""
        if self.connection_pool:
            try:
                return self.connection_pool.getconn()
            except Exception as e:
                print(f"❌ Ошибка получения соединения: {e}")
        return None

    def return_connection(self, conn):
        """Возврат соединения в пул"""
        if self.connection_pool and conn:
            try:
                self.connection_pool.putconn(conn)
            except:
                pass

    def init_database(self):
        """Создание таблиц, если они не существуют"""
        if self.use_mock:
            return
            
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            
            # Создаем таблицу groups
            cur.execute("""
                CREATE TABLE IF NOT EXISTS groups (
                    id SERIAL PRIMARY KEY,
                    group_number VARCHAR(10) UNIQUE NOT NULL,
                    course INTEGER NOT NULL CHECK (course BETWEEN 1 AND 5),
                    head_student_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Создаем таблицу students
            cur.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    full_name VARCHAR(100) NOT NULL,
                    birth_date DATE NOT NULL,
                    record_book_number VARCHAR(20) UNIQUE NOT NULL,
                    group_id INTEGER REFERENCES groups(id) ON DELETE SET NULL,
                    enrollment_date DATE DEFAULT CURRENT_DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Создаем таблицу teachers
            cur.execute("""
                CREATE TABLE IF NOT EXISTS teachers (
                    id SERIAL PRIMARY KEY,
                    full_name VARCHAR(100) NOT NULL,
                    department VARCHAR(100) NOT NULL,
                    position VARCHAR(50) NOT NULL,
                    academic_degree VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Создаем таблицу disciplines
            cur.execute("""
                CREATE TABLE IF NOT EXISTS disciplines (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    teacher_id INTEGER REFERENCES teachers(id) ON DELETE SET NULL,
                    hours INTEGER NOT NULL CHECK (hours > 0),
                    semester INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 10),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Создаем таблицу grades
            cur.execute("""
                CREATE TABLE IF NOT EXISTS grades (
                    id SERIAL PRIMARY KEY,
                    student_id INTEGER REFERENCES students(id) ON DELETE CASCADE,
                    discipline_id INTEGER REFERENCES disciplines(id) ON DELETE CASCADE,
                    grade INTEGER CHECK (grade BETWEEN 2 AND 5),
                    grade_date DATE DEFAULT CURRENT_DATE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(student_id, discipline_id, grade_date)
                )
            """)
            
            conn.commit()
            print("✅ Таблицы созданы")
            
            # Добавляем тестовые данные
            self.insert_initial_data(conn, cur)
            
            cur.close()
            self.return_connection(conn)
            
        except Exception as e:
            print(f"❌ Ошибка при создании таблиц: {e}")

    def insert_initial_data(self, conn, cur):
        """Добавление начальных данных"""
        try:
            # Проверяем, есть ли данные
            cur.execute("SELECT COUNT(*) FROM groups")
            count = cur.fetchone()[0]
            
            if count == 0:
                print("Добавление начальных данных...")
                
                # Группы
                cur.execute("""
                    INSERT INTO groups (group_number, course) VALUES 
                    ('ИС-21', 2),
                    ('ИС-22', 2),
                    ('ПИ-31', 3)
                """)
                
                # Преподаватели
                cur.execute("""
                    INSERT INTO teachers (full_name, department, position, academic_degree) VALUES 
                    ('Петрова Мария Ивановна', 'Информационных технологий', 'Доцент', 'Кандидат наук'),
                    ('Смирнов Алексей Александрович', 'Информационных технологий', 'Профессор', 'Доктор наук'),
                    ('Козлова Елена Владимировна', 'Математики', 'Старший преподаватель', 'Нет')
                """)
                
                # Студенты
                cur.execute("""
                    INSERT INTO students (full_name, birth_date, record_book_number, group_id) VALUES 
                    ('Иванов Иван Иванович', '2000-01-15', 'ЗК-001', 1),
                    ('Петров Петр Петрович', '2000-03-20', 'ЗК-002', 1),
                    ('Сидорова Анна Сергеевна', '2001-05-10', 'ЗК-003', 2)
                """)
                
                # Дисциплины
                cur.execute("""
                    INSERT INTO disciplines (name, teacher_id, hours, semester) VALUES 
                    ('Базы данных', 1, 72, 1),
                    ('Программирование', 2, 144, 1),
                    ('Математический анализ', 3, 108, 1)
                """)
                
                # Старосты
                cur.execute("UPDATE groups SET head_student_id = 1 WHERE group_number = 'ИС-21'")
                cur.execute("UPDATE groups SET head_student_id = 2 WHERE group_number = 'ИС-22'")
                
                # Оценки
                cur.execute("""
                    INSERT INTO grades (student_id, discipline_id, grade, grade_date) VALUES 
                    (1, 1, 5, '2026-02-15'),
                    (2, 2, 4, '2026-02-16'),
                    (3, 3, 3, '2026-02-17')
                """)
                
                conn.commit()
                print("✅ Начальные данные добавлены")
                
        except Exception as e:
            print(f"⚠️ Ошибка при добавлении данных: {e}")
            conn.rollback()

    def _init_mock_data(self):
        """Инициализация мок-данных"""
        return {
            'groups': [
                {'id': 1, 'group_number': 'ИС-21', 'course': 2, 'head_student_id': 1, 'student_count': 2, 'head_name': 'Иванов Иван Иванович'},
                {'id': 2, 'group_number': 'ИС-22', 'course': 2, 'head_student_id': 2, 'student_count': 1, 'head_name': 'Петров Петр Петрович'},
                {'id': 3, 'group_number': 'ПИ-31', 'course': 3, 'head_student_id': None, 'student_count': 0, 'head_name': None}
            ],
            'students': [
                {'id': 1, 'full_name': 'Иванов Иван Иванович', 'birth_date': '2000-01-15', 'record_book_number': 'ЗК-001', 'group_id': 1, 'group_number': 'ИС-21'},
                {'id': 2, 'full_name': 'Петров Петр Петрович', 'birth_date': '2000-03-20', 'record_book_number': 'ЗК-002', 'group_id': 1, 'group_number': 'ИС-21'},
                {'id': 3, 'full_name': 'Сидорова Анна Сергеевна', 'birth_date': '2001-05-10', 'record_book_number': 'ЗК-003', 'group_id': 2, 'group_number': 'ИС-22'}
            ],
            'teachers': [
                {'id': 1, 'full_name': 'Петрова Мария Ивановна', 'department': 'Информационных технологий', 'position': 'Доцент', 'academic_degree': 'Кандидат наук'},
                {'id': 2, 'full_name': 'Смирнов Алексей Александрович', 'department': 'Информационных технологий', 'position': 'Профессор', 'academic_degree': 'Доктор наук'},
                {'id': 3, 'full_name': 'Козлова Елена Владимировна', 'department': 'Математики', 'position': 'Старший преподаватель', 'academic_degree': 'Нет'}
            ],
            'disciplines': [
                {'id': 1, 'name': 'Базы данных', 'teacher_id': 1, 'hours': 72, 'semester': 1, 'teacher_name': 'Петрова Мария Ивановна'},
                {'id': 2, 'name': 'Программирование', 'teacher_id': 2, 'hours': 144, 'semester': 1, 'teacher_name': 'Смирнов Алексей Александрович'},
                {'id': 3, 'name': 'Математический анализ', 'teacher_id': 3, 'hours': 108, 'semester': 1, 'teacher_name': 'Козлова Елена Владимировна'}
            ],
            'grades': [
                {'id': 1, 'student_id': 1, 'discipline_id': 1, 'grade': 5, 'grade_date': '2026-02-15', 'student_name': 'Иванов Иван Иванович', 'record_book_number': 'ЗК-001', 'group_id': 1, 'group_number': 'ИС-21', 'discipline_name': 'Базы данных', 'teacher_name': 'Петрова Мария Ивановна'},
                {'id': 2, 'student_id': 2, 'discipline_id': 2, 'grade': 4, 'grade_date': '2026-02-16', 'student_name': 'Петров Петр Петрович', 'record_book_number': 'ЗК-002', 'group_id': 1, 'group_number': 'ИС-21', 'discipline_name': 'Программирование', 'teacher_name': 'Смирнов Алексей Александрович'},
                {'id': 3, 'student_id': 3, 'discipline_id': 3, 'grade': 3, 'grade_date': '2026-02-17', 'student_name': 'Сидорова Анна Сергеевна', 'record_book_number': 'ЗК-003', 'group_id': 2, 'group_number': 'ИС-22', 'discipline_name': 'Математический анализ', 'teacher_name': 'Козлова Елена Владимировна'}
            ]
        }

    def execute_query(self, query, params=None, fetch_one=False, fetch_all=False):
        """Выполнение SQL запроса"""
        conn = None
        try:
            conn = self.get_connection()
            if not conn:
                return {"error": "Нет подключения к БД"}
            
            # Убедимся, что автокоммит включен для корректной работы
            conn.autocommit = True
            
            cur = conn.cursor(cursor_factory=RealDictCursor)
            cur.execute(query, params or ())
            
            if fetch_one:
                result = cur.fetchone()
                print(f"DEBUG execute_query fetch_one: {result}")
            elif fetch_all:
                result = cur.fetchall()
                print(f"DEBUG execute_query fetch_all: {len(result)} rows")
            else:
                result = {"status": "success", "rows_affected": cur.rowcount}
            
            cur.close()
            return result
            
        except Exception as e:
            print(f"DEBUG execute_query error: {e}")
            if conn:
                conn.rollback()
            return {"error": str(e)}
        finally:
            if conn:
                self.return_connection(conn)

    def format_date_ru(self, date_value):
        """Форматирование даты в российский формат"""
        if date_value is None:
            return ''
        if isinstance(date_value, str):
            # Парсим строку даты
            try:
                dt = datetime.strptime(date_value, '%Y-%m-%d')
                return dt.strftime('%d.%m.%Y')
            except:
                return date_value
        if isinstance(date_value, datetime):
            return date_value.strftime('%d.%m.%Y')
        return str(date_value)

    def get_students(self):
        """Получение списка студентов"""
        if self.use_mock:
            return self.mock_data['students']
        
        # Прямой запрос для отладки
        query = """
            SELECT s.id, s.full_name, s.birth_date, s.record_book_number, 
                   s.group_id, s.enrollment_date, g.group_number 
            FROM students s 
            LEFT JOIN groups g ON s.group_id = g.id 
            ORDER BY s.id
        """
        print(f"DEBUG: Executing get_students query...")
        result = self.execute_query(query, fetch_all=True)
        
        print(f"DEBUG: Raw result type: {type(result)}, len: {len(result) if isinstance(result, list) else 'N/A'}")
        
        # Форматируем даты для русского формата
        if isinstance(result, list):
            for row in result:
                if 'birth_date' in row:
                    row['birth_date'] = self.format_date_ru(row['birth_date'])
                if 'enrollment_date' in row:
                    row['enrollment_date'] = self.format_date_ru(row['enrollment_date'])
        
        print(f"DEBUG: Returning {len(result)} students")
        return result

    def get_groups(self):
        """Получение списка групп"""
        if self.use_mock:
            return self.mock_data['groups']
        query = """
            SELECT g.*, 
                   COUNT(s.id) as student_count,
                   (SELECT full_name FROM students WHERE id = g.head_student_id) as head_name
            FROM groups g
            LEFT JOIN students s ON g.id = s.group_id
            GROUP BY g.id
            ORDER BY g.id
        """
        result = self.execute_query(query, fetch_all=True)
        if isinstance(result, list):
            for row in result:
                if 'created_at' in row:
                    row['created_at'] = self.format_date_ru(row['created_at'])
        return result

    def get_teachers(self):
        """Получение списка преподавателей"""
        if self.use_mock:
            return self.mock_data['teachers']
        query = "SELECT * FROM teachers ORDER BY id"
        result = self.execute_query(query, fetch_all=True)
        if isinstance(result, list):
            for row in result:
                if 'created_at' in row:
                    row['created_at'] = self.format_date_ru(row['created_at'])
        return result

    def get_disciplines(self):
        """Получение списка дисциплин"""
        if self.use_mock:
            return self.mock_data['disciplines']
        query = """
            SELECT d.*, t.full_name as teacher_name 
            FROM disciplines d 
            LEFT JOIN teachers t ON d.teacher_id = t.id 
            ORDER BY d.id
        """
        return self.execute_query(query, fetch_all=True)

    def get_grades(self):
        """Получение списка оценок"""
        if self.use_mock:
            return self.mock_data['grades']
        query = """
            SELECT gr.id, gr.student_id, gr.discipline_id, gr.grade, gr.grade_date,
                   s.full_name as student_name, s.record_book_number, s.group_id,
                   g.group_number, d.name as discipline_name, t.full_name as teacher_name
            FROM grades gr
            JOIN students s ON gr.student_id = s.id
            LEFT JOIN groups g ON s.group_id = g.id
            JOIN disciplines d ON gr.discipline_id = d.id
            LEFT JOIN teachers t ON d.teacher_id = t.id
            ORDER BY gr.grade_date DESC
        """
        result = self.execute_query(query, fetch_all=True)
        # Форматируем даты
        if isinstance(result, list):
            for row in result:
                if 'grade_date' in row:
                    row['grade_date'] = self.format_date_ru(row['grade_date'])
        return result

    def get_stats(self):
        """Получение статистики"""
        if self.use_mock:
            return {
                'students': len(self.mock_data['students']),
                'groups': len(self.mock_data['groups']),
                'teachers': len(self.mock_data['teachers']),
                'disciplines': len(self.mock_data['disciplines'])
            }
        
        stats = {}
        
        result = self.execute_query("SELECT COUNT(*) as cnt FROM students", fetch_one=True)
        stats['students'] = result.get('cnt', 0) if result else 0
        
        result = self.execute_query("SELECT COUNT(*) as cnt FROM groups", fetch_one=True)
        stats['groups'] = result.get('cnt', 0) if result else 0
        
        result = self.execute_query("SELECT COUNT(*) as cnt FROM teachers", fetch_one=True)
        stats['teachers'] = result.get('cnt', 0) if result else 0
        
        result = self.execute_query("SELECT COUNT(*) as cnt FROM disciplines", fetch_one=True)
        stats['disciplines'] = result.get('cnt', 0) if result else 0
        
        return stats

    def add_student(self, data):
        """Добавление студента"""
        if self.use_mock:
            # Получаем максимальный ID и добавляем +1
            max_id = max([s['id'] for s in self.mock_data['students']], default=0)
            new_id = max_id + 1
            # Находим номер группы по group_id
            group_number = '—'
            if data.get('group_id'):
                for group in self.mock_data['groups']:
                    if group['id'] == data['group_id']:
                        group_number = group['group_number']
                        break
            new_student = {
                'id': new_id,
                'full_name': data['full_name'],
                'birth_date': data['birth_date'],
                'record_book_number': data['record_book_number'],
                'group_id': data['group_id'],
                'group_number': group_number
            }
            self.mock_data['students'].append(new_student)
            return {'id': new_id}
        
        conn = None
        try:
            conn = self.get_connection()
            if not conn:
                return {"error": "Нет подключения к БД"}
            
            conn.autocommit = True
            cur = conn.cursor(cursor_factory=RealDictCursor)
            
            # Сначала получаем следующий ID из последовательности
            cur.execute("SELECT nextval('students_id_seq') as new_id")
            result = cur.fetchone()
            new_id = result['new_id']
            
            # Вставляем студента с полученным ID
            query = """
                INSERT INTO students (id, full_name, birth_date, record_book_number, group_id)
                VALUES (%s, %s, %s, %s, %s)
            """
            params = (new_id, data['full_name'], data['birth_date'], data['record_book_number'], data['group_id'])
            cur.execute(query, params)
            
            print(f"DEBUG add_student: inserted with id = {new_id}")
            
            cur.close()
            self.return_connection(conn)
            
            return {'id': new_id}
            
        except Exception as e:
            print(f"DEBUG add_student error: {e}")
            if conn:
                conn.rollback()
            return {'error': str(e)}
        finally:
            if conn:
                self.return_connection(conn)

    def add_group(self, data):
        """Добавление группы"""
        if self.use_mock:
            new_id = len(self.mock_data['groups']) + 1
            new_group = {
                'id': new_id,
                'group_number': data['group_number'],
                'course': data['course'],
                'head_student_id': data.get('head_student_id'),
                'student_count': 0,
                'head_name': None
            }
            self.mock_data['groups'].append(new_group)
            return {'id': new_id}
        query = """
            INSERT INTO groups (group_number, course, head_student_id)
            VALUES (%s, %s, %s)
            RETURNING id
        """
        params = (data['group_number'], data['course'], data.get('head_student_id'))
        result = self.execute_query(query, params, fetch_one=True)
        return result

    def add_teacher(self, data):
        """Добавление преподавателя"""
        if self.use_mock:
            new_id = len(self.mock_data['teachers']) + 1
            new_teacher = {
                'id': new_id,
                'full_name': data['full_name'],
                'department': data['department'],
                'position': data['position'],
                'academic_degree': data['academic_degree']
            }
            self.mock_data['teachers'].append(new_teacher)
            return {'id': new_id}
        query = """
            INSERT INTO teachers (full_name, department, position, academic_degree)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """
        params = (data['full_name'], data['department'], data['position'], data['academic_degree'])
        result = self.execute_query(query, params, fetch_one=True)
        return result

    def add_discipline(self, data):
        """Добавление дисциплины"""
        if self.use_mock:
            new_id = len(self.mock_data['disciplines']) + 1
            new_discipline = {
                'id': new_id,
                'name': data['name'],
                'teacher_id': data['teacher_id'],
                'hours': data['hours'],
                'semester': data['semester'],
                'teacher_name': 'Петрова Мария Ивановна'
            }
            self.mock_data['disciplines'].append(new_discipline)
            return {'id': new_id}
        query = """
            INSERT INTO disciplines (name, teacher_id, hours, semester)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """
        params = (data['name'], data['teacher_id'], data['hours'], data['semester'])
        result = self.execute_query(query, params, fetch_one=True)
        return result

    def add_grade(self, data):
        """Добавление оценки"""
        if self.use_mock:
            new_id = len(self.mock_data['grades']) + 1
            new_grade = {
                'id': new_id,
                'student_id': data['student_id'],
                'discipline_id': data['discipline_id'],
                'grade': data['grade'],
                'grade_date': data['grade_date'],
                'student_name': 'Иванов Иван Иванович',
                'record_book_number': 'ЗК-001',
                'group_number': 'ИС-21',
                'discipline_name': 'Базы данных'
            }
            self.mock_data['grades'].append(new_grade)
            return {'id': new_id}
        query = """
            INSERT INTO grades (student_id, discipline_id, grade, grade_date)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """
        params = (data['student_id'], data['discipline_id'], data['grade'], data['grade_date'])
        result = self.execute_query(query, params, fetch_one=True)
        return result

    def update_student(self, student_id, data):
        """Обновление студента"""
        if self.use_mock:
            for student in self.mock_data['students']:
                if student['id'] == student_id:
                    student['full_name'] = data.get('full_name', student['full_name'])
                    student['birth_date'] = data.get('birth_date', student['birth_date'])
                    student['record_book_number'] = data.get('record_book_number', student['record_book_number'])
                    student['group_id'] = data.get('group_id', student['group_id'])
            return {'status': 'success'}
        
        query = """
            UPDATE students 
            SET full_name = %s, birth_date = %s, record_book_number = %s, group_id = %s
            WHERE id = %s
        """
        params = (data['full_name'], data['birth_date'], data['record_book_number'], data['group_id'], student_id)
        return self.execute_query(query, params)

    def delete_student(self, student_id):
        """Удаление студента"""
        if self.use_mock:
            self.mock_data['students'] = [s for s in self.mock_data['students'] if s['id'] != student_id]
            return {'status': 'success'}
        query = "DELETE FROM students WHERE id = %s"
        return self.execute_query(query, (student_id,))

    def delete_group(self, group_id):
        """Удаление группы"""
        if self.use_mock:
            self.mock_data['groups'] = [g for g in self.mock_data['groups'] if g['id'] != group_id]
            return {'status': 'success'}
        query = "DELETE FROM groups WHERE id = %s"
        return self.execute_query(query, (group_id,))

    def delete_teacher(self, teacher_id):
        """Удаление преподавателя"""
        if self.use_mock:
            self.mock_data['teachers'] = [t for t in self.mock_data['teachers'] if t['id'] != teacher_id]
            return {'status': 'success'}
        query = "DELETE FROM teachers WHERE id = %s"
        return self.execute_query(query, (teacher_id,))

    def delete_discipline(self, discipline_id):
        """Удаление дисциплины"""
        if self.use_mock:
            self.mock_data['disciplines'] = [d for d in self.mock_data['disciplines'] if d['id'] != discipline_id]
            return {'status': 'success'}
        query = "DELETE FROM disciplines WHERE id = %s"
        return self.execute_query(query, (discipline_id,))

    def get_group_report(self, group_id):
        """Отчёт по группе"""
        if self.use_mock:
            group_students = [s for s in self.mock_data['students'] if s.get('group_id') == group_id]
            result = []
            for student in group_students:
                student_grades = [g for g in self.mock_data['grades'] if g['student_id'] == student['id']]
                grades_list = [g['grade'] for g in student_grades]
                
                good_grades = len([g for g in grades_list if g >= 4])
                bad_grades = len([g for g in grades_list if g < 3])
                average_grade = round(sum(grades_list) / len(grades_list), 2) if grades_list else None
                
                result.append({
                    'full_name': student['full_name'],
                    'record_book_number': student['record_book_number'],
                    'average_grade': average_grade,
                    'good_grades': good_grades,
                    'bad_grades': bad_grades
                })
            return result
        
        query = """
            SELECT 
                s.full_name,
                s.record_book_number,
                ROUND(AVG(gr.grade), 2) as average_grade,
                COUNT(CASE WHEN gr.grade >= 4 THEN 1 END) as good_grades,
                COUNT(CASE WHEN gr.grade < 3 THEN 1 END) as bad_grades
            FROM students s
            LEFT JOIN grades gr ON s.id = gr.student_id
            WHERE s.group_id = %s
            GROUP BY s.id, s.full_name, s.record_book_number
            ORDER BY average_grade DESC
        """
        return self.execute_query(query, (group_id,), fetch_all=True)

    def get_discipline_report(self, discipline_id):
        """Отчёт по дисциплине"""
        if self.use_mock:
            result = []
            for grade in self.mock_data['grades']:
                if grade['discipline_id'] == discipline_id:
                    student = next((s for s in self.mock_data['students'] if s['id'] == grade['student_id']), None)
                    if student:
                        result.append({
                            'full_name': student['full_name'],
                            'group_number': student.get('group_number', '—'),
                            'grade': grade['grade'],
                            'grade_date': grade['grade_date']
                        })
            return result
        
        query = """
            SELECT 
                s.full_name,
                g.group_number,
                gr.grade,
                gr.grade_date
            FROM grades gr
            JOIN students s ON gr.student_id = s.id
            JOIN groups g ON s.group_id = g.id
            WHERE gr.discipline_id = %s
            ORDER BY gr.grade_date DESC
        """
        result = self.execute_query(query, (discipline_id,), fetch_all=True)
        if isinstance(result, list):
            for row in result:
                if 'grade_date' in row:
                    row['grade_date'] = self.format_date_ru(row['grade_date'])
        return result

    def get_debts_report(self):
        """Отчёт о задолженностях"""
        if self.use_mock:
            result = []
            for grade in self.mock_data['grades']:
                if grade['grade'] < 3:
                    student = next((s for s in self.mock_data['students'] if s['id'] == grade['student_id']), None)
                    discipline = next((d for d in self.mock_data['disciplines'] if d['id'] == grade['discipline_id']), None)
                    
                    if student and discipline:
                        result.append({
                            'full_name': student['full_name'],
                            'group_number': student.get('group_number', '—'),
                            'discipline_name': discipline['name'],
                            'grade': grade['grade']
                        })
            return result
        
        query = """
            SELECT DISTINCT
                s.full_name,
                g.group_number,
                d.name as discipline_name,
                gr.grade
            FROM students s
            JOIN groups g ON s.group_id = g.id
            JOIN grades gr ON s.id = gr.student_id
            JOIN disciplines d ON gr.discipline_id = d.id
            WHERE gr.grade < 3
            ORDER BY g.group_number, s.full_name
        """
        return self.execute_query(query, fetch_all=True)

# Создание глобального экземпляра БД
db = Database()
