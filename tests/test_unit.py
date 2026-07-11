"""
tests/test_unit.py
Unit tests for account and auth logic using an in-memory SQLite database.
Run from the project root:  pytest tests/
"""
import os
import sqlite3
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "BACKEND"))

from werkzeug.security import generate_password_hash


class _NoCloseConn:
    def __init__(self, conn):
        self._conn = conn

    def close(self):
        pass

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def __enter__(self):
        return self._conn.__enter__()

    def __exit__(self, *args):
        return self._conn.__exit__(*args)


def _make_in_memory_db():
    raw = sqlite3.connect(":memory:")
    raw.row_factory = sqlite3.Row
    with raw:
        raw.execute("""
            CREATE TABLE users (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)
        raw.execute("""
            CREATE TABLE accounts (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
                balance REAL NOT NULL DEFAULT 0.00 CHECK (balance >= 0)
            )
        """)
        raw.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            ("testuser", generate_password_hash("correct-pass")),
        )
        raw.execute("INSERT INTO accounts (user_id, balance) VALUES (1, 500.00)")
    return _NoCloseConn(raw)


import database as db_module
import account as acct_module
import auth as auth_module


class TestDeposit(unittest.TestCase):
    def setUp(self):
        self._conn = _make_in_memory_db()
        self._orig_get_conn = db_module.get_connection
        db_module.get_connection = lambda: self._conn

    def tearDown(self):
        db_module.get_connection = self._orig_get_conn

    def _balance(self):
        return self._conn.execute(
            "SELECT balance FROM accounts WHERE user_id = 1"
        ).fetchone()["balance"]

    def test_deposit_increases_balance(self):
        acct_module.deposit(1, 200.00)
        self.assertAlmostEqual(self._balance(), 700.00, places=2)

    def test_deposit_zero_raises(self):
        with self.assertRaises(ValueError):
            acct_module.deposit(1, 0)

    def test_deposit_negative_raises(self):
        with self.assertRaises(ValueError):
            acct_module.deposit(1, -50)

    def test_deposit_decimal_precision(self):
        acct_module.deposit(1, 0.01)
        self.assertAlmostEqual(self._balance(), 500.01, places=2)


class TestWithdraw(unittest.TestCase):
    def setUp(self):
        self._conn = _make_in_memory_db()
        self._orig_get_conn = db_module.get_connection
        db_module.get_connection = lambda: self._conn

    def tearDown(self):
        db_module.get_connection = self._orig_get_conn

    def _balance(self):
        return self._conn.execute(
            "SELECT balance FROM accounts WHERE user_id = 1"
        ).fetchone()["balance"]

    def test_withdraw_reduces_balance(self):
        ok, new_bal = acct_module.withdraw(1, 100.00)
        self.assertTrue(ok)
        self.assertAlmostEqual(new_bal, 400.00, places=2)

    def test_withdraw_exact_balance(self):
        ok, new_bal = acct_module.withdraw(1, 500.00)
        self.assertTrue(ok)
        self.assertAlmostEqual(new_bal, 0.00, places=2)

    def test_withdraw_overdraft_returns_failure(self):
        ok, msg = acct_module.withdraw(1, 999.00)
        self.assertFalse(ok)
        self.assertIn("Insufficient", msg)

    def test_withdraw_overdraft_does_not_change_balance(self):
        acct_module.withdraw(1, 999.00)
        self.assertAlmostEqual(self._balance(), 500.00, places=2)

    def test_withdraw_zero_raises(self):
        with self.assertRaises(ValueError):
            acct_module.withdraw(1, 0)

    def test_withdraw_negative_raises(self):
        with self.assertRaises(ValueError):
            acct_module.withdraw(1, -10)


class TestGetBalance(unittest.TestCase):
    def setUp(self):
        self._conn = _make_in_memory_db()
        self._orig_get_conn = db_module.get_connection
        db_module.get_connection = lambda: self._conn

    def tearDown(self):
        db_module.get_connection = self._orig_get_conn

    def test_get_balance_returns_correct_value(self):
        bal = acct_module.get_balance(1)
        self.assertAlmostEqual(bal, 500.00, places=2)

    def test_get_balance_missing_account_raises(self):
        with self.assertRaises(RuntimeError):
            acct_module.get_balance(9999)


class TestLoginUser(unittest.TestCase):
    def setUp(self):
        self._conn = _make_in_memory_db()
        self._orig_get_conn = db_module.get_connection
        db_module.get_connection = lambda: self._conn

    def tearDown(self):
        db_module.get_connection = self._orig_get_conn

    def test_login_correct_credentials(self):
        ok, user = auth_module.login_user("testuser", "correct-pass")
        self.assertTrue(ok)
        self.assertEqual(user["username"], "testuser")

    def test_login_wrong_password(self):
        ok, msg = auth_module.login_user("testuser", "wrong-pass")
        self.assertFalse(ok)
        self.assertIn("Invalid", msg)

    def test_login_unknown_user(self):
        ok, msg = auth_module.login_user("nobody", "anything")
        self.assertFalse(ok)
        self.assertIn("Invalid", msg)

    def test_login_empty_username(self):
        ok, msg = auth_module.login_user("", "pass")
        self.assertFalse(ok)
        self.assertIn("required", msg.lower())

    def test_login_empty_password(self):
        ok, msg = auth_module.login_user("testuser", "")
        self.assertFalse(ok)
        self.assertIn("required", msg.lower())

    def test_login_same_error_for_wrong_pass_and_unknown_user(self):
        _, msg_wrong_pass = auth_module.login_user("testuser", "bad")
        _, msg_no_user    = auth_module.login_user("ghost",    "bad")
        self.assertEqual(msg_wrong_pass, msg_no_user)


if __name__ == "__main__":
    unittest.main()
