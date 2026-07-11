"""
account.py — Balance retrieval and atomic deposit / withdrawal operations.
"""
import database as _db


def get_balance(user_id):
    conn = _db.get_connection()
    try:
        row = conn.execute(
            "SELECT balance FROM accounts WHERE user_id = ?", (user_id,)
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise RuntimeError(f"No account found for user_id={user_id}.")
    return round(float(row["balance"]), 2)


def deposit(user_id, amount):
    if amount <= 0:
        raise ValueError("Deposit amount must be greater than zero.")
    amount = round(amount, 2)
    conn = _db.get_connection()
    try:
        with conn:
            row = conn.execute(
                "SELECT balance FROM accounts WHERE user_id = ?", (user_id,)
            ).fetchone()
            if row is None:
                raise RuntimeError(f"No account found for user_id={user_id}.")
            new_balance = round(float(row["balance"]) + amount, 2)
            conn.execute(
                "UPDATE accounts SET balance = ? WHERE user_id = ?",
                (new_balance, user_id),
            )
    finally:
        conn.close()
    return True, new_balance


def withdraw(user_id, amount):
    if amount <= 0:
        raise ValueError("Withdrawal amount must be greater than zero.")
    amount = round(amount, 2)
    conn = _db.get_connection()
    try:
        with conn:
            row = conn.execute(
                "SELECT balance FROM accounts WHERE user_id = ?", (user_id,)
            ).fetchone()
            if row is None:
                raise RuntimeError(f"No account found for user_id={user_id}.")
            current = round(float(row["balance"]), 2)
            if amount > current:
                return False, f"Insufficient funds. Your balance is \u00a3{current:,.2f}."
            new_balance = round(current - amount, 2)
            conn.execute(
                "UPDATE accounts SET balance = ? WHERE user_id = ?",
                (new_balance, user_id),
            )
    finally:
        conn.close()
    return True, new_balance
