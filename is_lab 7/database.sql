-- Схема базы данных для ERP системы v4.0

-- Таблица подразделений
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    name TEXT NOT NULL
);

-- Таблица основных средств
CREATE TABLE IF NOT EXISTS fixed_assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department_id INTEGER,
    internal_code TEXT,
    FOREIGN KEY(department_id) REFERENCES departments(id)
);

-- Таблица контрагентов
CREATE TABLE IF NOT EXISTS contractors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    inn TEXT,
    marked_for_deletion INTEGER DEFAULT 0
);

-- Начальные данные для тестирования
INSERT INTO departments (code, name) VALUES ('ПРД1', 'Производственный цех');
INSERT INTO departments (code, name) VALUES ('АДМ', 'Администрация');
INSERT INTO departments (code, name) VALUES ('СКЛ', 'Центральный склад');

INSERT INTO contractors (name, inn) VALUES ('ООО МеталлПром', '7701010101');
INSERT INTO contractors (name, inn) VALUES ('ИП Петров А.В.', '5001020304');
INSERT INTO contractors (name, inn) VALUES ('ЗАО ТехноСнаб', '7701010101'); -- Намеренный дубль для проверки ИНН