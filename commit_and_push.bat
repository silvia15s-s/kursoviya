@echo off
REM ============================================
REM Скрипт для коммита проекта на GitHub
REM ============================================

echo.
echo ============================================
echo Установка и настройка Git
echo ============================================
echo.

REM Проверяем, есть ли Git
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Git не установлен!
    echo.
    echo Пожалуйста, скачайте и установите Git:
    echo https://git-scm.com/download/win
    echo.
    echo После установки перезапустите этот скрипт.
    pause
    exit /b 1
)

echo Git найден!
echo.

REM Настройка Git (если нужно)
echo Настройка Git...
git config --global user.email "your-email@example.com"
git config --global user.name "Your Name"

echo.
echo ============================================
echo Инициализация репозитория
echo ============================================
echo.

REM Инициализируем репозиторий (если не инициализирован)
if not exist ".git" (
    git init
    echo.
) else (
    echo Репозиторий уже инициализирован
)

echo.
echo ============================================
echo Создание .gitignore
echo ============================================
echo.

REM Создаем .gitignore
echo # Python > .gitignore
echo __pycache__/ >> .gitignore
echo *.pyc >> .gitignore
echo .pytest_cache/ >> .gitignore
echo venv/ >> .gitignore
echo env/ >> .gitignore
echo *.db >> .gitignore
echo .env >> .gitignore
echo *.log >> .gitignore
echo node_modules/ >> .gitignore
echo .DS_Store >> .gitignore
echo.

echo ============================================
echo Добавление файлов в индекс
echo ============================================
echo.

REM Добавляем все файлы
git add -A

echo.
echo ============================================
echo Создание коммита
echo ============================================
echo.

REM Создаем коммит
git commit -m "Fix: Students not being created, checkbox alignment in reports

- Fixed saveStudent() to convert group_id to integer
- Fixed add_student() to properly lookup group number
- Added CSS styles for checkboxes with alignment
- Added unit tests for database and app"

echo.
echo ============================================
echo Настройка удаленного репозитория
echo ============================================
echo.

REM Добавляем удаленный репозиторий
git remote add origin https://github.com/silvia15s-s/kursoviya.git

echo.
echo ============================================
echo Отправка на GitHub
echo ============================================
echo.

REM Отправляем на GitHub
git push -u origin main

echo.
echo ============================================
echo Готово!
echo ============================================
echo.
echo Ваш проект успешно запушен на GitHub:
echo https://github.com/silvia15s-s/kursoviya
echo.

pause
