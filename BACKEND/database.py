"""
database.py — SQLite connection management, schema initialisation, and seed data.
"""
import os
import sqlite3

from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "banking.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_connection()
    try:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id       INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT    NOT NULL UNIQUE,
                    password TEXT    NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS accounts (
                    id      INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL UNIQUE
                                REFERENCES users(id) ON DELETE CASCADE,
                    balance REAL    NOT NULL DEFAULT 0.00
                                CHECK (balance >= 0)
                )
            """)
    finally:
        conn.close()


def seed_db():
    conn = get_connection()
    try:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()
        if row["cnt"] == 0:
            hashed = generate_password_hash("password123")
            with conn:
                cur = conn.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    ("john", hashed),
                )
                user_id = cur.lastrowid
                conn.execute(
                    "INSERT INTO accounts (user_id, balance) VALUES (?, ?)",
                    (user_id, 1000.00),
                )
    finally:
        conn.close()
