"""
tests/test_integration.py
Integration tests using Flask's built-in test client and an in-memory DB.
Run from the project root:  pytest tests/
"""
import os
import sqlite3
import sys
import unittest

BACKEND = os.path.join(os.path.dirname(__file__), "..", "BACKEND")
sys.path.insert(0, BACKEND)

from werkzeug.security import generate_password_hash
import database as db_module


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


def _setup_test_db():
    raw = sqlite3.connect(":memory:")
    raw.row_factory = sqlite3.Row
    raw.execute("PRAGMA foreign_keys = ON")
    with raw:
        raw.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)
        raw.execute("""
            CREATE TABLE accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
                balance REAL NOT NULL DEFAULT 0.00 CHECK(balance >= 0)
            )
        """)
        raw.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            ("john", generate_password_hash("password123")),
        )
        raw.execute("INSERT INTO accounts (user_id, balance) VALUES (1, 1000.00)")
    return _NoCloseConn(raw)


def _make_client(conn):
    import importlib
    import app as app_module
    importlib.reload(app_module)
    app_module.app.config["TESTING"]          = True
    app_module.app.config["SECRET_KEY"]       = "test-secret"
    app_module.app.config["WTF_CSRF_ENABLED"] = False
    db_module.get_connection = lambda: conn
    app_module.auth_module._db.get_connection    = lambda: conn
    app_module.account_module._db.get_connection = lambda: conn
    return app_module.app.test_client()


class TestLoginRoute(unittest.TestCase):
    def setUp(self):
        self._conn   = _setup_test_db()
        self._client = _make_client(self._conn)

    def test_get_login_returns_200(self):
        r = self._client.get("/login")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Login", r.data)

    def test_post_login_valid_redirects_to_dashboard(self):
        r = self._client.post("/login",
            data={"username": "john", "password": "password123"},
            follow_redirects=False)
        self.assertEqual(r.status_code, 302)
        self.assertIn("/dashboard", r.headers["Location"])

    def test_post_login_invalid_returns_200_with_error(self):
        r = self._client.post("/login", data={"username": "john", "password": "wrong"})
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Invalid", r.data)

    def test_post_login_empty_username_shows_error(self):
        r = self._client.post("/login", data={"username": "", "password": "x"})
        self.assertIn(b"required", r.data.lower())

    def test_root_redirects_to_login(self):
        r = self._client.get("/", follow_redirects=False)
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])


class TestProtectedRoutes(unittest.TestCase):
    def setUp(self):
        self._conn   = _setup_test_db()
        self._client = _make_client(self._conn)

    def _login(self):
        self._client.post("/login", data={"username": "john", "password": "password123"})

    def test_dashboard_without_session_redirects(self):
        r = self._client.get("/dashboard", follow_redirects=False)
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_dashboard_with_session_returns_200(self):
        self._login()
        r = self._client.get("/dashboard")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"john", r.data.lower())
        self.assertIn(b"1000", r.data)


class TestDepositRoute(unittest.TestCase):
    def setUp(self):
        self._conn   = _setup_test_db()
        self._client = _make_client(self._conn)
        self._client.post("/login", data={"username": "john", "password": "password123"})

    def _balance(self):
        return self._conn.execute(
            "SELECT balance FROM accounts WHERE user_id = 1"
        ).fetchone()["balance"]

    def test_valid_deposit_redirects_and_updates_balance(self):
        r = self._client.post("/deposit", data={"amount": "250"}, follow_redirects=False)
        self.assertEqual(r.status_code, 302)
        self.assertAlmostEqual(self._balance(), 1250.00, places=2)

    def test_empty_amount_returns_error(self):
        r = self._client.post("/deposit", data={"amount": ""})
        self.assertIn(b"required", r.data.lower())

    def test_negative_amount_returns_error(self):
        r = self._client.post("/deposit", data={"amount": "-10"})
        self.assertEqual(r.status_code, 400)


class TestWithdrawRoute(unittest.TestCase):
    def setUp(self):
        self._conn   = _setup_test_db()
        self._client = _make_client(self._conn)
        self._client.post("/login", data={"username": "john", "password": "password123"})

    def _balance(self):
        return self._conn.execute(
            "SELECT balance FROM accounts WHERE user_id = 1"
        ).fetchone()["balance"]

    def test_valid_withdrawal_redirects_and_updates_balance(self):
        r = self._client.post("/withdraw", data={"amount": "300"}, follow_redirects=False)
        self.assertEqual(r.status_code, 302)
        self.assertAlmostEqual(self._balance(), 700.00, places=2)

    def test_overdraft_returns_error_and_balance_unchanged(self):
        r = self._client.post("/withdraw", data={"amount": "9999"})
        self.assertEqual(r.status_code, 400)
        self.assertIn(b"Insufficient", r.data)
        self.assertAlmostEqual(self._balance(), 1000.00, places=2)


class TestLogout(unittest.TestCase):
    def setUp(self):
        self._conn   = _setup_test_db()
        self._client = _make_client(self._conn)
        self._client.post("/login", data={"username": "john", "password": "password123"})

    def test_logout_redirects_to_login(self):
        r = self._client.get("/logout", follow_redirects=False)
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_dashboard_after_logout_redirects(self):
        self._client.get("/logout")
        r = self._client.get("/dashboard", follow_redirects=False)
        self.assertEqual(r.status_code, 302)


if __name__ == "__main__":
    unittest.main()
