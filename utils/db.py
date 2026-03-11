from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Iterator

DB_PATH = Path("data/life_os.db")


def _ensure_data_dir() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    _ensure_data_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tx_date TEXT NOT NULL,
                tx_type TEXT NOT NULL CHECK(tx_type IN ('income', 'expense')),
                amount REAL NOT NULL CHECK(amount >= 0),
                category TEXT NOT NULL,
                payment_method TEXT,
                note TEXT,
                is_recurring INTEGER NOT NULL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount >= 0),
                UNIQUE(month, category)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_date TEXT NOT NULL,
                name TEXT NOT NULL,
                completed INTEGER NOT NULL CHECK(completed IN (0,1)),
                UNIQUE(habit_date, name)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                due_date TEXT,
                priority TEXT NOT NULL CHECK(priority IN ('low', 'medium', 'high')),
                category TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS health_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                log_date TEXT NOT NULL,
                log_type TEXT NOT NULL,
                title TEXT NOT NULL,
                quantity REAL,
                quality INTEGER,
                notes TEXT
            )
            """
        )

        conn.commit()


def seed_defaults() -> None:
    month = date.today().strftime("%Y-%m")
    default_budgets = {
        "Vivienda": 0,
        "Comida": 0,
        "Transporte": 0,
        "Salud": 0,
        "Ocio": 0,
        "Educación": 0,
        "Otros": 0,
    }

    with get_conn() as conn:
        cur = conn.cursor()
        for category, amount in default_budgets.items():
            cur.execute(
                """
                INSERT OR IGNORE INTO budgets (month, category, amount)
                VALUES (?, ?, ?)
                """,
                (month, category, amount),
            )
        conn.commit()
