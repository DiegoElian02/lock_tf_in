from __future__ import annotations

from datetime import date

import pandas as pd

from utils.db import get_conn


def get_transactions(start_date: str | None = None, end_date: str | None = None) -> pd.DataFrame:
    query = "SELECT * FROM transactions WHERE 1=1"
    params: list[str] = []
    if start_date:
        query += " AND tx_date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND tx_date <= ?"
        params.append(end_date)
    query += " ORDER BY tx_date DESC, id DESC"

    with get_conn() as conn:
        return pd.read_sql_query(query, conn, params=params)


def add_transaction(tx_date: str, tx_type: str, amount: float, category: str, payment_method: str, note: str, is_recurring: bool) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO transactions (tx_date, tx_type, amount, category, payment_method, note, is_recurring)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (tx_date, tx_type, amount, category, payment_method, note, int(is_recurring)),
        )
        conn.commit()


def get_month_summary(month: str) -> dict[str, float]:
    start = f"{month}-01"
    end = f"{month}-31"
    with get_conn() as conn:
        income = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE tx_type = 'income' AND tx_date BETWEEN ? AND ?",
            (start, end),
        ).fetchone()[0]
        expense = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE tx_type = 'expense' AND tx_date BETWEEN ? AND ?",
            (start, end),
        ).fetchone()[0]

    return {
        "income": float(income),
        "expense": float(expense),
        "balance": float(income - expense),
    }


def get_budgets(month: str) -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query(
            "SELECT * FROM budgets WHERE month = ? ORDER BY category",
            conn,
            params=[month],
        )


def upsert_budget(month: str, category: str, amount: float) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO budgets (month, category, amount)
            VALUES (?, ?, ?)
            ON CONFLICT(month, category) DO UPDATE SET amount = excluded.amount
            """,
            (month, category, amount),
        )
        conn.commit()


def category_expense_by_month(month: str) -> pd.DataFrame:
    start = f"{month}-01"
    end = f"{month}-31"
    with get_conn() as conn:
        return pd.read_sql_query(
            """
            SELECT category, SUM(amount) AS spent
            FROM transactions
            WHERE tx_type = 'expense' AND tx_date BETWEEN ? AND ?
            GROUP BY category
            ORDER BY spent DESC
            """,
            conn,
            params=[start, end],
        )


def get_daily_expenses_last_30d() -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query(
            """
            SELECT tx_date, SUM(amount) AS spent
            FROM transactions
            WHERE tx_type = 'expense' AND tx_date >= date('now','-30 day')
            GROUP BY tx_date
            ORDER BY tx_date
            """,
            conn,
        )


def get_habits(habit_date: str) -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query(
            "SELECT name, completed FROM habits WHERE habit_date = ? ORDER BY name",
            conn,
            params=[habit_date],
        )


def upsert_habit(habit_date: str, name: str, completed: bool) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO habits (habit_date, name, completed)
            VALUES (?, ?, ?)
            ON CONFLICT(habit_date, name) DO UPDATE SET completed = excluded.completed
            """,
            (habit_date, name, int(completed)),
        )
        conn.commit()


def add_task(title: str, due_date: str | None, priority: str, category: str, notes: str) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO tasks (title, due_date, priority, category, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (title, due_date, priority, category, notes),
        )
        conn.commit()


def get_tasks() -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query(
            "SELECT * FROM tasks ORDER BY completed ASC, due_date IS NULL, due_date ASC, priority DESC",
            conn,
        )


def set_task_completed(task_id: int, completed: bool) -> None:
    with get_conn() as conn:
        conn.execute("UPDATE tasks SET completed = ? WHERE id = ?", (int(completed), task_id))
        conn.commit()


def add_health_log(log_date: str, log_type: str, title: str, quantity: float | None, quality: int | None, notes: str) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO health_logs (log_date, log_type, title, quantity, quality, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (log_date, log_type, title, quantity, quality, notes),
        )
        conn.commit()


def get_health_logs(days: int = 7) -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query(
            """
            SELECT * FROM health_logs
            WHERE log_date >= date('now', ?)
            ORDER BY log_date DESC, id DESC
            """,
            conn,
            params=[f"-{days} day"],
        )


def pending_tasks_count() -> int:
    with get_conn() as conn:
        count = conn.execute("SELECT COUNT(*) FROM tasks WHERE completed = 0").fetchone()[0]
    return int(count)


def today_expense() -> float:
    today = date.today().isoformat()
    with get_conn() as conn:
        value = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE tx_type = 'expense' AND tx_date = ?",
            (today,),
        ).fetchone()[0]
    return float(value)
