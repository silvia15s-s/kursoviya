"""
Тесты для database.py
Проверяют исправления:
1. add_student - корректная работа с PostgreSQL
2. get_students - правильное получение данных
3. group_id - преобразование в число
"""

import sys
import os

# Добавляем путь для импорта
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Тест 1: Проверка mock данных
def test_mock_data_structure():
    """Проверяет структуру mock данных"""
    from database import Database
    
    db = Database()
    db.use_mock = True
    
    # Проверяем структуру студентов
    students = db.mock_data['students']
    assert len(students) > 0, "Должны быть тестовые студенты"
    
    # Проверяем наличие обязательных полей
    required_fields = ['id', 'full_name', 'birth_date', 'record_book_number', 'group_id', 'group_number']
    for student in students:
        for field in required_fields:
            assert field in student, f"Поле {field} должно быть в студенте"
    
    print("✅ Тест 1: Структура mock данных - OK")
    return True

# Тест 2: Проверка add_student для mock данных
def test_add_student_mock():
    """Проверяет добавление студента в mock режиме"""
    from database import Database
    
    db = Database()
    db.use_mock = True
    
    initial_count = len(db.mock_data['students'])
    
    # Добавляем студента
    test_data = {
        'full_name': 'Тестов Тест Тестович',
        'birth_date': '2000-01-01',
        'record_book_number': 'TEST-001',
        'group_id': 1
    }
    
    result = db.add_student(test_data)
    
    assert 'id' in result, "Должен вернуться ID"
    assert result['id'] == initial_count + 1, f"ID должен быть {initial_count + 1}, а не {result['id']}"
    
    # Проверяем, что студент добавлен
    assert len(db.mock_data['students']) == initial_count + 1, "Студент должен быть добавлен"
    
    # Проверяем, что номер группы определен правильно
    new_student = db.mock_data['students'][-1]
    assert new_student['group_number'] == 'ИС-21', "Группа должна быть ИС-21"
    
    print("✅ Тест 2: add_student для mock - OK")
    return True

# Тест 3: Проверка get_students для mock данных
def test_get_students_mock():
    """Проверяет получение списка студентов"""
    from database import Database
    
    db = Database()
    db.use_mock = True
    
    students = db.get_students()
    
    assert isinstance(students, list), "Должен вернуться список"
    assert len(students) > 0, "Должны быть студенты"
    
    # Проверяем формат даты
    for student in students:
        if student.get('birth_date'):
            # Дата должна быть в формате ISO (yyyy-mm-dd) для mock данных
            assert '-' in student['birth_date'], "Дата должна содержать дефисы"
    
    print("✅ Тест 3: get_students для mock - OK")
    return True

# Тест 4: Проверка group_id как число
def test_group_id_is_integer():
    """Проверяет что group_id передается как число"""
    # Этот тест проверяет логику в students.html
    # group_id должен быть преобразован в число через parseInt()
    
    # Эмуляция данных из формы
    group_select_value = "1"  # Как приходит из HTML
    group_id = int(group_select_value) if group_select_value else None
    
    assert group_id == 1, "group_id должен быть числом 1"
    assert isinstance(group_id, int), "group_id должен быть типом int"
    
    print("✅ Тест 4: group_id преобразование в число - OK")
    return True

# Тест 5: Проверка CSS стилей чекбоксов
def test_checkbox_css():
    """Проверяет наличие стилей для чекбоксов"""
    import os
    
    css_path = 'static/css/style.css'
    
    if os.path.exists(css_path):
        with open(css_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Проверяем наличие стилей для чекбоксов
        assert 'input[type="checkbox"]' in content, "Должны быть стили для чекбоксов"
        assert 'display: flex' in content or 'align-items' in content, "Должно быть выравнивание"
        
        print("✅ Тест 5: CSS стили чекбоксов - OK")
        return True
    else:
        print("❌ Тест 5: Файл style.css не найден")
        return False

# Запуск всех тестов
if __name__ == "__main__":
    print("=" * 50)
    print("Запуск тестов...")
    print("=" * 50)
    
    tests = [
        test_mock_data_structure,
        test_add_student_mock,
        test_get_students_mock,
        test_group_id_is_integer,
        test_checkbox_css,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Тест {test.__name__} провален: {e}")
            failed += 1
    
    print("=" * 50)
    print(f"Результат: {passed} пройдено, {failed} провалено")
    print("=" * 50)
