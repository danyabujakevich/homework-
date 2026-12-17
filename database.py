import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).with_name("finance.db")


def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL CHECK(type IN ('income', 'expense'))
        );

        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            currency TEXT NOT NULL DEFAULT 'UAH'
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL CHECK(amount > 0),
            description TEXT NOT NULL,
            date TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            account_id INTEGER NOT NULL,
            FOREIGN KEY(category_id) REFERENCES categories(id),
            FOREIGN KEY(account_id) REFERENCES accounts(id)
        );
        """)

        default_categories = [
            ("Зарплата", "income"),
            ("Подарки", "income"),
            ("Еда", "expense"),
            ("Транспорт", "expense"),
            ("Развлечения", "expense"),
            ("Покупки", "expense"),
        ]
        for name, kind in default_categories:
            conn.execute(
                "INSERT OR IGNORE INTO categories(name, type) VALUES (?, ?)",
                (name, kind),
            )

        conn.execute(
            "INSERT OR IGNORE INTO accounts(name, currency) VALUES (?, ?)",
            ("Основной счёт", "UAH"),
        )
