import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "mood_tracker.db")

class DatabaseHandler:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # ── Инициализация ────────────────────────────────────────────────────────

    def init_db(self):
        """Создаёт таблицы, если они не существуют."""
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with self.get_connection() as conn:
            if os.path.exists(schema_path):
                with open(schema_path, "r", encoding="utf-8") as f:
                    conn.executescript(f.read())
            else:
                self._create_tables(conn)

    def _create_tables(self, conn):
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                username    TEXT,
                remind_time TEXT,
                created_at  TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS entries (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                date        TEXT NOT NULL,
                mood        INTEGER NOT NULL CHECK(mood BETWEEN 1 AND 5),
                work_hours  REAL NOT NULL DEFAULT 0,
                sleep_hours REAL NOT NULL DEFAULT 0,
                comment     TEXT,
                created_at  TEXT DEFAULT (datetime('now')),
                UNIQUE(user_id, date)
            );

            CREATE INDEX IF NOT EXISTS idx_entries_user_date ON entries(user_id, date);
        """)

    # ── Пользователи ─────────────────────────────────────────────────────────

    def get_or_create_user(self, telegram_id: int, username: str) -> dict:
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
            ).fetchone()
            if row:
                return dict(row)
            conn.execute(
                "INSERT INTO users (telegram_id, username) VALUES (?, ?)",
                (telegram_id, username)
            )
            return {"telegram_id": telegram_id, "username": username}

    def get_user(self, telegram_id: int):
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
            ).fetchone()
            return dict(row) if row else None

    def set_remind_time(self, telegram_id: int, time_str: str):
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE users SET remind_time = ? WHERE telegram_id = ?",
                (time_str, telegram_id)
            )

    def get_users_with_remind(self, time_str: str) -> list:
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM users WHERE remind_time = ?", (time_str,)
            ).fetchall()
            return [dict(r) for r in rows]

    # ── Записи ───────────────────────────────────────────────────────────────

    def _get_user_db_id(self, telegram_id: int):
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT id FROM users WHERE telegram_id = ?", (telegram_id,)
            ).fetchone()
            return row["id"] if row else None

    def save_entry(self, user_id: int, date: str, mood: int,
                   work_hours: float, sleep_hours: float, comment: str = None):
        db_uid = self._get_user_db_id(user_id)
        if not db_uid:
            return
        with self.get_connection() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO entries
                   (user_id, date, mood, work_hours, sleep_hours, comment)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (db_uid, date, mood, work_hours, sleep_hours, comment)
            )

    def entry_exists(self, telegram_id: int, date: str) -> bool:
        db_uid = self._get_user_db_id(telegram_id)
        if not db_uid:
            return False
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT 1 FROM entries WHERE user_id = ? AND date = ?",
                (db_uid, date)
            ).fetchone()
            return row is not None

    def delete_entry(self, telegram_id: int, date: str):
        db_uid = self._get_user_db_id(telegram_id)
        if not db_uid:
            return
        with self.get_connection() as conn:
            conn.execute(
                "DELETE FROM entries WHERE user_id = ? AND date = ?",
                (db_uid, date)
            )

    def get_history(self, telegram_id: int, limit: int = 10) -> list:
        db_uid = self._get_user_db_id(telegram_id)
        if not db_uid:
            return []
        with self.get_connection() as conn:
            rows = conn.execute(
                """SELECT date, mood, work_hours, sleep_hours, comment
                   FROM entries WHERE user_id = ?
                   ORDER BY date DESC LIMIT ?""",
                (db_uid, limit)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_entries_for_period(self, telegram_id: int, days: int) -> list:
        db_uid = self._get_user_db_id(telegram_id)
        if not db_uid:
            return []
        with self.get_connection() as conn:
            rows = conn.execute(
                """SELECT date, mood, work_hours, sleep_hours, comment
                   FROM entries
                   WHERE user_id = ?
                     AND date >= date('now', ? || ' days')
                   ORDER BY date ASC""",
                (db_uid, f"-{days}")
            ).fetchall()
            return [dict(r) for r in rows]

    def clear_user_data(self, telegram_id: int):
        db_uid = self._get_user_db_id(telegram_id)
        if not db_uid:
            return
        with self.get_connection() as conn:
            conn.execute("DELETE FROM entries WHERE user_id = ?", (db_uid,))
