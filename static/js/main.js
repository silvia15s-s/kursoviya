// Общие функции для всех страниц

// Функции для работы с модальными окнами
function openModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

// Функция выхода
function logout() {
    if (confirm('Вы уверены, что хотите выйти?')) {
        window.location.href = '/logout';
    }
}

// Закрытие модальных окон при клике вне их области
window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.classList.remove('active');
    }
};

// Функции для отчётов
function generateReport(type) {
    let url = '';
    let title = '';
    
    switch(type) {
        case 'group':
            const groupId = document.getElementById('reportGroup')?.value;
            if (!groupId) {
                alert('Выберите группу');
                return;
            }
            url = `/api/reports/group/${groupId}`;
            title = 'Отчёт по группе';
            break;
        case 'discipline':
            const disciplineId = document.getElementById('reportDiscipline')?.value;
            if (!disciplineId) {
                alert('Выберите дисциплину');
                return;
            }
            url = `/api/reports/discipline/${disciplineId}`;
            title = 'Отчёт по дисциплине';
            break;
        case 'debts':
            url = '/api/reports/debts';
            title = 'Академическая задолженность';
            break;
        default:
            return;
    }
    
    fetch(url)
        .then(response => response.json())
        .then(data => {
            console.log(data);
            alert(`${title} сформирован. Проверьте консоль для просмотра данных.`);
        });
}