import sqlite3
from datetime import date, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "construction_firm.db"
SCHEMA_PATH = BASE_DIR.parent / "docs" / "schema.sql"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(force: bool = False):
    if force and DB_PATH.exists():
        DB_PATH.unlink()
    if DB_PATH.exists():
        return
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        seed_data(conn)


def seed_data(conn: sqlite3.Connection):
    today = date.today()

    employees = [
        ("Кузнецов Илья Сергеевич", "Прораб", "+7 900 100-10-10", "active"),
        ("Орлова Мария Павловна", "Инженер ПТО", "+7 900 100-10-11", "active"),
        ("Федоров Алексей Викторович", "Сметчик", "+7 900 100-10-12", "active"),
        ("Никитина Анна Игоревна", "Менеджер проекта", "+7 900 100-10-13", "active"),
        ("Соловьев Дмитрий Олегович", "Бухгалтер", "+7 900 100-10-14", "active"),
    ]
    conn.executemany("INSERT INTO employees(full_name, position, phone, status) VALUES (?, ?, ?, ?)", employees)

    users = [
        ("admin", "admin123", "Администратор", "admin", None),
        ("director", "director123", "Руководитель", "director", None),
        ("manager", "manager123", "Менеджер проекта", "manager", 4),
        ("engineer", "engineer123", "Инженер", "engineer", 2),
        ("accountant", "accountant123", "Бухгалтер", "accountant", 5),
    ]
    conn.executemany("INSERT INTO users(login, password, full_name, role, employee_id) VALUES (?, ?, ?, ?, ?)", users)

    clients = [
        ('ООО "СеверСтрой"', "+7 495 111-22-33", "client@severstroy.ru", "Москва, ул. Лесная, 12"),
        ('АО "Городские кварталы"', "+7 495 333-44-55", "office@gkvartal.ru", "Москва, пр-т Мира, 45"),
        ("ИП Смирнов П.А.", "+7 916 222-10-20", "smirnov@example.ru", "Московская область, г. Реутов"),
    ]
    conn.executemany("INSERT INTO clients(name, phone, email, address) VALUES (?, ?, ?, ?)", clients)

    projects = [
        ("Ремонт офисного здания", "Москва, ул. Новая, 7", 1, "repair", "in_progress", str(today - timedelta(days=20)), str(today + timedelta(days=35)), 4500000),
        ("Строительство складского блока", "МО, г. Химки, промзона", 2, "construction", "planned", str(today + timedelta(days=7)), str(today + timedelta(days=120)), 18700000),
        ("Отделка торгового помещения", "Москва, ТЦ Восток", 3, "finishing", "in_progress", str(today - timedelta(days=12)), str(today + timedelta(days=18)), 2100000),
    ]
    conn.executemany("""
        INSERT INTO projects(name, address, client_id, project_type, status, start_date, end_date, budget)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, projects)

    contracts = [
        ("Д-2026-001", 1, 1, str(today - timedelta(days=22)), 4500000, "active"),
        ("Д-2026-002", 2, 2, str(today - timedelta(days=3)), 18700000, "draft"),
        ("Д-2026-003", 3, 3, str(today - timedelta(days=14)), 2100000, "active"),
    ]
    conn.executemany("INSERT INTO contracts(number, client_id, project_id, sign_date, amount, status) VALUES (?, ?, ?, ?, ?, ?)", contracts)

    resources = [
        ("Бетон М300", "материал", "м3", 55, 12, 5800, 10),
        ("Кирпич строительный", "материал", "шт", 12000, 2500, 18, 2000),
        ("Гипсокартон", "материал", "лист", 320, 70, 490, 60),
        ("Экскаватор JCB", "техника", "смена", 8, 2, 16500, 2),
        ("Бригада отделочников", "персонал", "чел.-день", 45, 10, 5200, 12),
        ("Монтажная бригада", "персонал", "чел.-день", 38, 9, 6100, 10),
    ]
    conn.executemany("INSERT INTO resources(name, category, unit, quantity, reserved, unit_cost, min_balance) VALUES (?, ?, ?, ?, ?, ?, ?)", resources)

    tasks = [
        (1, "Демонтаж перегородок", "Подготовка помещений к ремонту", 1, 4, "done", "medium", str(today - timedelta(days=18)), str(today - timedelta(days=12)), 100),
        (1, "Монтаж инженерных сетей", "Прокладка электрики и слаботочных линий", 2, 1, "in_progress", "high", str(today - timedelta(days=10)), str(today + timedelta(days=6)), 68),
        (1, "Финишная отделка", "Шпаклевка, окраска, укладка покрытия", 1, 4, "planned", "medium", str(today + timedelta(days=7)), str(today + timedelta(days=28)), 0),
        (2, "Подготовка площадки", "Разметка, расчистка, временные коммуникации", 1, 4, "planned", "high", str(today + timedelta(days=7)), str(today + timedelta(days=20)), 0),
        (2, "Фундаментные работы", "Земляные работы и заливка фундамента", 1, 2, "planned", "high", str(today + timedelta(days=21)), str(today + timedelta(days=48)), 0),
        (3, "Обмер помещения", "Контроль размеров и уточнение спецификации", 2, 4, "done", "low", str(today - timedelta(days=12)), str(today - timedelta(days=10)), 100),
        (3, "Монтаж перегородок", "Установка каркасов и листовых материалов", 2, 1, "in_progress", "medium", str(today - timedelta(days=8)), str(today + timedelta(days=4)), 55),
    ]
    conn.executemany("""
        INSERT INTO tasks(project_id, title, description, responsible_employee_id, created_by_user_id, status, priority, start_date, due_date, progress)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, tasks)

    task_resources = [(2, 3, 40), (2, 5, 12), (4, 4, 3), (5, 1, 20), (7, 3, 55), (7, 6, 8)]
    conn.executemany("INSERT INTO task_resources(task_id, resource_id, planned_quantity) VALUES (?, ?, ?)", task_resources)

    requests = [
        (1, 3, 4, 35, "pending", "Нужен запас для финишной отделки"),
        (3, 6, 2, 6, "approved", "Для ускорения монтажа перегородок"),
    ]
    conn.executemany("INSERT INTO resource_requests(project_id, resource_id, requester_user_id, quantity, status, comment) VALUES (?, ?, ?, ?, ?, ?)", requests)

    risks = [
        (1, "Задержка поставки отделочных материалов", 4, 4, "Согласовать альтернативного поставщика и минимальный складской остаток", "open"),
        (2, "Недостаток техники на подготовительном этапе", 3, 5, "Заранее зарезервировать экскаватор и транспорт", "controlled"),
        (3, "Перерасход трудозатрат из-за изменения планировки", 3, 3, "Уточнить ведомость работ до начала монтажа", "open"),
    ]
    conn.executemany("INSERT INTO project_risks(project_id, title, probability, impact, mitigation, status) VALUES (?, ?, ?, ?, ?, ?)", risks)

    audit = [
        (1, "Создание тестовых данных", "Инициализация базы данных учебного проекта"),
        (4, "Планирование работ", "Добавлены задачи по объектам"),
        (2, "Настройка прав", "Сформированы роли пользователей и ограничения доступа"),
    ]
    conn.executemany("INSERT INTO audit_logs(user_id, action, details) VALUES (?, ?, ?)", audit)
