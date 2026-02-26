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
    
    # Пробуем добавить студента напрямую
    cur.execute("""
        INSERT INTO students (full_name, birth_date, record_book_number, group_id)
        VALUES (%s, %s, %s, %s)
        RETURNING id
    """, ('Тестовый студент', '2000-01-01', 'ТЕСТ-001', 1))
    
    new_id = cur.fetchone()[0]
    print(f"Добавлен студент с ID: {new_id}")
    
    # Коммитим
    conn.commit()
    print("Коммит выполнен")
    
    # Проверяем
    cur.execute("SELECT COUNT(*) FROM students")
    count = cur.fetchone()[0]
    print(f"Количество студентов после добавления: {count}")
    
    cur.close()
    conn.close()
    
except Exception as e:
    print(f"Ошибка: {e}")
    import traceback
    traceback.print_exc()
