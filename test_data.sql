-- ============================================================
--  test_data.sql — Тестовые данные (15 записей за 15 дней)
--  Запускай ПОСЛЕ schema.sql: sqlite3 mood_tracker.db < test_data.sql
-- ============================================================

-- Тестовый пользователь (замени telegram_id на свой для тестов)
INSERT OR IGNORE INTO users (telegram_id, username, remind_time)
VALUES (123456789, 'test_user', '20:00');

-- 15 записей за последние 15 дней
INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-14 days'), 3, 4.0, 7.5, 'Обычный день, ничего особенного'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-13 days'), 2, 6.0, 5.5, 'Много работал, мало спал — устал'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-12 days'), 4, 3.0, 9.0, 'Хорошо отдохнул, продуктивный день'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-11 days'), 5, 5.0, 8.5, 'Отличный день! Всё получилось'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-10 days'), 4, 4.5, 8.0, NULL
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-9 days'), 3, 2.0, 7.0, 'Выходной, не очень продуктивно'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-8 days'), 2, 7.0, 5.0, 'Дедлайн, не выспался совсем'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-7 days'), 3, 4.0, 7.5, NULL
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-6 days'), 4, 3.5, 8.0, 'Хороший день'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-5 days'), 5, 4.0, 9.0, 'Суперпродуктивный день!'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-4 days'), 3, 3.0, 7.0, NULL
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-3 days'), 4, 5.0, 8.5, 'Доделал проект, доволен собой'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-2 days'), 2, 6.5, 5.5, 'Снова мало спал, надо исправляться'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now', '-1 days'), 4, 4.0, 8.0, 'Нормальный день'
  FROM users u WHERE u.telegram_id = 123456789;

INSERT OR IGNORE INTO entries (user_id, date, mood, work_hours, sleep_hours, comment)
SELECT u.id, date('now'), 5, 3.0, 9.0, 'Сегодня отличный день!'
  FROM users u WHERE u.telegram_id = 123456789;
