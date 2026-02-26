import psycopg2

# Тест подключения к базе данных
DB_CONFIG = {
    'host': 'localhost',
    'port': '5432',
    'database': 'deanery_db',
    'user': 'postgres',
    'password': '123'
}

def test_connection():
    try:
        print("Попытка подключения к PostgreSQL...")
        conn = psycopg2.connect(**DB_CONFIG)
        print("✅ Подключение успешно!")
        
        cur = conn.cursor()
        
        # Проверяем таблицы
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = cur.fetchall()
        
        print(f"Таблицы в базе: {tables}")
        
        # Проверяем данные
        for table in tables:
            table_name = table[0]
            cur.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cur.fetchone()[0]
            print(f"Таблица {table_name}: {count} записей")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    test_connection()
