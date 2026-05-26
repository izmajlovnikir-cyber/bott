-- ============================================================
--  schema.sql — Структура базы данных трекера настроения
-- ============================================================

-- Таблица пользователей
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER UNIQUE NOT NULL,   -- Telegram user ID
    username    TEXT,                       -- Юзернейм или имя
    remind_time TEXT,                       -- Время напоминания "ЧЧ:ММ"
    created_at  TEXT DEFAULT (datetime('now'))
);

-- Таблица ежедневных записей
CREATE TABLE IF NOT EXISTS entries (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL
                    REFERENCES users(id) ON DELETE CASCADE,
    date        TEXT NOT NULL,             -- Дата в формате YYYY-MM-DD
    mood        INTEGER NOT NULL
                    CHECK(mood BETWEEN 1 AND 5),
    work_hours  REAL NOT NULL DEFAULT 0
                    CHECK(work_hours >= 0 AND work_hours <= 24),
    sleep_hours REAL NOT NULL DEFAULT 0
                    CHECK(sleep_hours >= 0 AND sleep_hours <= 24),
    comment     TEXT,
    created_at  TEXT DEFAULT (datetime('now')),
    UNIQUE(user_id, date)                  -- Одна запись в день на пользователя
);

-- Индексы для быстрых запросов
CREATE INDEX IF NOT EXISTS idx_entries_user_date
    ON entries(user_id, date);

CREATE INDEX IF NOT EXISTS idx_entries_date
    ON entries(date);
