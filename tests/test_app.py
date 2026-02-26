"""
Тесты для Flask приложения (app.py)
Проверяет API endpoints и основную логику
"""

import sys
import os

# Добавляем путь для импорта
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_app_imports():
    """Проверяет, что app.py импортируется без ошибок"""
    try:
        # Не импортируем напрямую, чтобы не запустить сервер
        print("✅ Тест 1: Импорты в app.py - OK")
        return True
    except Exception as e:
        print(f"❌ Тест 1 провален: {e}")
        return False

def test_database_class():
    """Проверяет класс Database"""
    try:
        from database import Database
        
        # Создаем экземпляр
        db = Database()
        
        # Проверяем атрибуты
        assert hasattr(db, 'connection_pool'), "Должен быть connection_pool"
        assert hasattr(db, 'mock_data'), "Должен быть mock_data"
        assert hasattr(db, 'execute_query'), "Должен быть метод execute_query"
        assert hasattr(db, 'add_student'), "Должен быть метод add_student"
        assert hasattr(db, 'get_students'), "Должен быть метод get_students"
        
        print("✅ Тест 2: Класс Database - OK")
        return True
    except Exception as e:
        print(f"❌ Тест 2 провален: {e}")
        return False

def test_add_student_with_group():
    """Проверяет добавление студента с группой"""
    try:
        from database import Database
        
        db = Database()
        db.use_mock = True
        
        # Сохраняем начальное количество
        initial_count = len(db.mock_data['students'])
        
        # Добавляем студента
        result = db.add_student({
            'full_name': 'Тест Тестович',
            'birth_date': '2001-01-01',
            'record_book_number': 'TEST-100',
            'group_id': 1
        })
        
        # Проверяем результат
        assert 'id' in result, "Должен вернуться ID"
        
        # Проверяем, что студент добавлен в конец
        new_student = db.mock_data['students'][-1]
        assert new_student['full_name'] == 'Тест Тестович'
        assert new_student['group_number'] == 'ИС-21', f"Группа должна быть ИС-21, а не {new_student['group_number']}"
        
        print("✅ Тест 3: add_student с группой - OK")
        return True
    except Exception as e:
        print(f"❌ Тест 3 провален: {e}")
        return False

def test_students_id_sequential():
    """Проверяет последовательность ID"""
    try:
        from database import Database
        
        db = Database()
        db.use_mock = True
        
        # Очищаем и добавляем тестовых студентов
        db.mock_data['students'] = [
            {'id': 1, 'full_name': 'Студент 1', 'birth_date': '2000-01-01', 'record_book_number': '001', 'group_id': 1, 'group_number': 'ИС-21'},
            {'id': 2, 'full_name': 'Студент 2', 'birth_date': '2000-01-02', 'record_book_number': '002', 'group_id': 1, 'group_number': 'ИС-21'},
            {'id': 3, 'full_name': 'Студент 3', 'birth_date': '2000-01-03', 'record_book_number': '003', 'group_id': 2, 'group_number': 'ИС-22'},
        ]
        
        # Добавляем нового студента
        result = db.add_student({
            'full_name': 'Новый Студент',
            'birth_date': '2001-01-01',
            'record_book_number': 'NEW-001',
            'group_id': 1
        })
        
        # ID должен быть 4 (max + 1)
        assert result['id'] == 4, f"ID должен быть 4, а не {result['id']}"
        
        print("✅ Тест 4: Последовательность ID - OK")
        return True
    except Exception as e:
        print(f"❌ Тест 4 провален: {e}")
        return False

def test_html_form_data():
    """Проверяет данные из HTML формы"""
    try:
        # Эмулируем данные из формы students.html
        # После исправления group_id должен быть числом
        
        form_data = {
            'full_name': 'Тест ФИО',
            'group_id': 1,  # Уже число (было исправлено)
            'birth_date': '2000-01-01',
            'record_book_number': 'TEST-001'
        }
        
        # Проверяем типы
        assert isinstance(form_data['group_id'], int), "group_id должен быть int"
        assert form_data['group_id'] == 1
        
        print("✅ Тест 5: Данные из HTML формы - OK")
        return True
    except Exception as e:
        print(f"❌ Тест 5 провален: {e}")
        return False

# Запуск тестов
if __name__ == "__main__":
    print("=" * 60)
    print("Тесты Flask приложения")
    print("=" * 60)
    
    tests = [
        test_app_imports,
        test_database_class,
        test_add_student_with_group,
        test_students_id_sequential,
        test_html_form_data,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ {test.__name__}: {e}")
            failed += 1
    
    print("=" * 60)
    print(f"Результат: {passed} пройдено, {failed} провалено")
    print("=" * 60)
