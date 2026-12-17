from datetime import date
from database import get_connection


def get_categories(kind=None):
    with get_connection() as conn:
        if kind:
            return conn.execute(
                "SELECT id, name, type FROM categories WHERE type = ? ORDER BY name",
                (kind,),
            ).fetchall()
        return conn.execute(
            "SELECT id, name, type FROM categories ORDER BY type, name"
        ).fetchall()


def get_accounts():
    with get_connection() as conn:
        return conn.execute("SELECT id, name, currency FROM accounts ORDER BY id").fetchall()


def add_category(name, kind):
    name = name.strip()
    if not name or kind not in ("income", "expense"):
        raise ValueError("Укажите название и тип категории.")
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO categories(name, type) VALUES (?, ?)", (name, kind)
        )


def add_account(name, currency="UAH"):
    name = name.strip()
    currency = currency.strip().upper()
    if not name or not currency:
        raise ValueError("Название счёта и валюта не должны быть пустыми.")
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO accounts(name, currency) VALUES (?, ?)", (name, currency)
        )


def add_transaction(amount, description, kind, category_id, account_id, tx_date=None):
    if amount <= 0:
        raise ValueError("Сумма должна быть больше нуля.")
    description = description.strip()
    if not description:
        raise ValueError("Описание не должно быть пустым.")
    tx_date = tx_date or date.today().isoformat()
    # Проверяем формат даты.
    date.fromisoformat(tx_date)

    with get_connection() as conn:
        category = conn.execute(
            "SELECT id FROM categories WHERE id = ? AND type = ?",
            (category_id, kind),
        ).fetchone()
        account = conn.execute(
            "SELECT id FROM accounts WHERE id = ?", (account_id,)
        ).fetchone()
        if not category or not account:
            raise ValueError("Не найдена категория или счёт.")
        conn.execute(
            """INSERT INTO transactions
               (amount, description, date, category_id, account_id)
               VALUES (?, ?, ?, ?, ?)""",
            (amount, description, tx_date, category_id, account_id),
        )


def list_transactions(category_id=None, start_date=None, end_date=None):
    query = """
        SELECT t.id, t.amount, t.description, t.date,
               c.name AS category, c.type, a.name AS account
        FROM transactions t
        INNER JOIN categories c ON t.category_id = c.id
        INNER JOIN accounts a ON t.account_id = a.id
        WHERE 1 = 1
    """
    params = []
    if category_id is not None:
        query += " AND t.category_id = ?"
        params.append(category_id)
    if start_date:
        date.fromisoformat(start_date)
        query += " AND t.date >= ?"
        params.append(start_date)
    if end_date:
        date.fromisoformat(end_date)
        query += " AND t.date <= ?"
        params.append(end_date)
    query += " ORDER BY t.date DESC, t.id DESC"

    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


def update_transaction(tx_id, amount, description, category_id, account_id, tx_date):
    if amount <= 0:
        raise ValueError("Сумма должна быть больше нуля.")
    if not description.strip():
        raise ValueError("Описание не должно быть пустым.")
    date.fromisoformat(tx_date)
    with get_connection() as conn:
        cursor = conn.execute(
            """UPDATE transactions
               SET amount = ?, description = ?, category_id = ?,
                   account_id = ?, date = ?
               WHERE id = ?""",
            (amount, description.strip(), category_id, account_id, tx_date, tx_id),
        )
        if cursor.rowcount == 0:
            raise ValueError("Транзакция с таким ID не найдена.")


def delete_transaction(tx_id):
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
        if cursor.rowcount == 0:
            raise ValueError("Транзакция с таким ID не найдена.")


def get_totals():
    with get_connection() as conn:
        row = conn.execute("""
            SELECT
                COALESCE(SUM(CASE WHEN c.type = 'income' THEN t.amount ELSE 0 END), 0) AS income,
                COALESCE(SUM(CASE WHEN c.type = 'expense' THEN t.amount ELSE 0 END), 0) AS expenses
            FROM transactions t
            INNER JOIN categories c ON t.category_id = c.id
        """).fetchone()
        return row["income"], row["expenses"], row["income"] - row["expenses"]


def expenses_by_category():
    with get_connection() as conn:
        return conn.execute("""
            SELECT c.name, SUM(t.amount) AS total_expenses
            FROM transactions t
            INNER JOIN categories c ON t.category_id = c.id
            WHERE c.type = 'expense'
            GROUP BY c.id, c.name
            HAVING SUM(t.amount) > 0
            ORDER BY total_expenses DESC
        """).fetchall()


def transaction_counts_by_category():
    # LEFT JOIN показывает также категории, в которых пока нет операций.
    with get_connection() as conn:
        return conn.execute("""
            SELECT c.name, COUNT(t.id) AS transactions_count
            FROM categories c
            LEFT JOIN transactions t ON c.id = t.category_id
            GROUP BY c.id, c.name
            ORDER BY c.name
        """).fetchall()
