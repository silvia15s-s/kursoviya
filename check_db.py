import psycopg2

# Подключение к новой базе данных
DB_CONFIG = {
    'host': 'localhost',
    'port': '5432',
    'database': 'deanery_db_new',
    'user': 'postgres',
    'password': '123'
}

try:
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    # Проверяем текущую базу данных
    cur.execute("SELECT current_database()")
    db_name = cur.fetchone()[0]
    print(f"Текущая база данных: {db_name}")
    
    # Проверяем студентов
    cur.execute("SELECT COUNT(*) FROM students")
    count = cur.fetchone()[0]
    print(f"Количество студентов: {count}")
    
    # Выводим всех студентов
    cur.execute("SELECT id, full_name, record_book_number FROM students ORDER BY id")
    students = cur.fetchall()
    print("\nСтуденты в базе:")
    for s in students:
        print(f"  ID: {s[0]}, ФИО: {s[1]}, № зачетки: {s[2]}")
    
    cur.close()
    conn.close()
    
except Exception as e:
    print(f"Ошибка: {e}")
