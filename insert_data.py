import psycopg2

# Подключение к базе данных
DB_CONFIG = {
    'host': 'localhost',
    'port': '5432',
    'database': 'deanery_db',
    'user': 'postgres',
    'password': '123'
}

def create_tables():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        print("Создание таблиц...")
        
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
        print("✅ Таблицы созданы!")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка при создании таблиц: {e}")

def insert_data():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        print("Добавление данных...")
        
        # Добавляем группы
        cur.execute("""
            INSERT INTO groups (group_number, course) VALUES 
            ('ИС-21', 2),
            ('ИС-22', 2),
            ('ПИ-31', 3)
            ON CONFLICT (group_number) DO NOTHING
        """)
        
        # Добавляем преподавателей
        cur.execute("""
            INSERT INTO teachers (full_name, department, position, academic_degree) VALUES 
            ('Петрова Мария Ивановна', 'Информационных технологий', 'Доцент', 'Кандидат наук'),
            ('Смирнов Алексей Александрович', 'Информационных технологий', 'Профессор', 'Доктор наук'),
            ('Козлова Елена Владимировна', 'Математики', 'Старший преподаватель', 'Нет')
        """)
        
        # Добавляем студентов
        cur.execute("""
            INSERT INTO students (full_name, birth_date, record_book_number, group_id) VALUES 
            ('Иванов Иван Иванович', '2000-01-15', 'ЗК-001', 1),
            ('Петров Петр Петрович', '2000-03-20', 'ЗК-002', 1),
            ('Сидорова Анна Сергеевна', '2001-05-10', 'ЗК-003', 2)
            ON CONFLICT (record_book_number) DO NOTHING
        """)
        
        # Добавляем дисциплины
        cur.execute("""
            INSERT INTO disciplines (name, teacher_id, hours, semester) VALUES 
            ('Базы данных', 1, 72, 1),
            ('Программирование', 2, 144, 1),
            ('Математический анализ', 3, 108, 1)
        """)
        
        # Обновляем старост
        cur.execute("UPDATE groups SET head_student_id = 1 WHERE group_number = 'ИС-21'")
        cur.execute("UPDATE groups SET head_student_id = 2 WHERE group_number = 'ИС-22'")
        
        # Добавляем оценки
        cur.execute("""
            INSERT INTO grades (student_id, discipline_id, grade, grade_date) VALUES 
            (1, 1, 5, '2026-02-15'),
            (2, 2, 4, '2026-02-16'),
            (3, 3, 3, '2026-02-17')
        """)
        
        conn.commit()
        print("✅ Все данные успешно добавлены!")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    create_tables()
    insert_data()
