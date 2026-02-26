import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Подключение к PostgreSQL для создания БД
DB_CONFIG = {
    'host': 'localhost',
    'port': '5432',
    'user': 'postgres',
    'password': '123'
}

DB_NAME = 'deanery_db_new'

def create_database():
    """Создание новой базы данных"""
    try:
        # Подключаемся к 默认ной БД postgres
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        
        # Проверяем, существует ли БД
        cur.execute(f"SELECT 1 FROM pg_database WHERE datname = '{DB_NAME}'")
        exists = cur.fetchone()
        
        if exists:
            print(f"База данных {DB_NAME} уже существует. Удаляем...")
            cur.execute(f"DROP DATABASE {DB_NAME}")
        
        # Создаем новую БД
        cur.execute(f"CREATE DATABASE {DB_NAME}")
        print(f"✅ База данных {DB_NAME} создана!")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка при создании БД: {e}")
        return False
    
    return True

def create_tables():
    """Создание таблиц"""
    try:
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_NAME
        )
        cur = conn.cursor()
        
        # Таблица групп
        cur.execute("""
            CREATE TABLE groups (
                id SERIAL PRIMARY KEY,
                group_number VARCHAR(10) UNIQUE NOT NULL,
                course INTEGER NOT NULL CHECK (course BETWEEN 1 AND 5),
                head_student_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица студентов
        cur.execute("""
            CREATE TABLE students (
                id SERIAL PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                birth_date DATE NOT NULL,
                record_book_number VARCHAR(20) UNIQUE NOT NULL,
                group_id INTEGER REFERENCES groups(id) ON DELETE SET NULL,
                enrollment_date DATE DEFAULT CURRENT_DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица преподавателей
        cur.execute("""
            CREATE TABLE teachers (
                id SERIAL PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                department VARCHAR(100) NOT NULL,
                position VARCHAR(50) NOT NULL,
                academic_degree VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица дисциплин
        cur.execute("""
            CREATE TABLE disciplines (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                teacher_id INTEGER REFERENCES teachers(id) ON DELETE SET NULL,
                hours INTEGER NOT NULL CHECK (hours > 0),
                semester INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 10),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица оценок
        cur.execute("""
            CREATE TABLE grades (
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
        print("✅ Таблицы созданы!")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка при создании таблиц: {e}")
        return False
    
    return True

def insert_data():
    """Вставка начальных данных"""
    try:
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_NAME
        )
        cur = conn.cursor()
        
        # Группы
        cur.execute("""
            INSERT INTO groups (group_number, course) VALUES 
            ('ИС-21', 2),
            ('ИС-22', 2),
            ('ПИ-31', 3)
            RETURNING id
        """)
        group_ids = cur.fetchall()
        
        # Преподаватели
        cur.execute("""
            INSERT INTO teachers (full_name, department, position, academic_degree) VALUES 
            ('Петрова Мария Ивановна', 'Информационных технологий', 'Доцент', 'Кандидат наук'),
            ('Смирнов Алексей Александрович', 'Информационных технологий', 'Профессор', 'Доктор наук'),
            ('Козлова Елена Владимировна', 'Математики', 'Старший преподаватель', 'Нет')
            RETURNING id
        """)
        teacher_ids = cur.fetchall()
        
        # Студенты
        cur.execute("""
            INSERT INTO students (full_name, birth_date, record_book_number, group_id) VALUES 
            ('Иванов Иван Иванович', '2000-01-15', 'ЗК-001', %s),
            ('Петров Петр Петрович', '2000-03-20', 'ЗК-002', %s),
            ('Сидорова Анна Сергеевна', '2001-05-10', 'ЗК-003', %s)
            RETURNING id
        """, (group_ids[0][0], group_ids[0][0], group_ids[1][0]))
        student_ids = cur.fetchall()
        
        # Дисциплины
        cur.execute("""
            INSERT INTO disciplines (name, teacher_id, hours, semester) VALUES 
            ('Базы данных', %s, 72, 1),
            ('Программирование', %s, 144, 1),
            ('Математический анализ', %s, 108, 1)
            RETURNING id
        """, (teacher_ids[0][0], teacher_ids[1][0], teacher_ids[2][0]))
        discipline_ids = cur.fetchall()
        
        # Оценки
        cur.execute("""
            INSERT INTO grades (student_id, discipline_id, grade, grade_date) VALUES 
            (%s, %s, 5, '2026-02-15'),
            (%s, %s, 4, '2026-02-16'),
            (%s, %s, 3, '2026-02-17')
        """, (
            student_ids[0][0], discipline_ids[0][0],
            student_ids[1][0], discipline_ids[1][0],
            student_ids[2][0], discipline_ids[2][0]
        ))
        
        # Старосты
        cur.execute("UPDATE groups SET head_student_id = %s WHERE group_number = 'ИС-21'", (student_ids[0][0],))
        cur.execute("UPDATE groups SET head_student_id = %s WHERE group_number = 'ИС-22'", (student_ids[1][0],))
        
        conn.commit()
        print("✅ Начальные данные добавлены!")
        
        # Проверка
        cur.execute("SELECT COUNT(*) FROM students")
        count = cur.fetchone()[0]
        print(f"✅ В таблице students: {count} записей")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка при добавлении данных: {e}")
        return False
    
    return True

if __name__ == '__main__':
    print("=" * 50)
    print("Создание новой базы данных...")
    print("=" * 50)
    
    if create_database():
        if create_tables():
            insert_data()
    
    print("=" * 50)
    print("Готово!")
    print(f"Новая база данных: {DB_NAME}")
    print("Теперь нужно обновить database.py для использования новой БД")
    print("=" * 50)
