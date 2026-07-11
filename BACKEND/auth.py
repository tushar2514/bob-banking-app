"""
auth.py — Login validation, session lifecycle, and login_required decorator.
"""
from functools import wraps

from flask import redirect, session, url_for
from werkzeug.security import check_password_hash

import database as _db


def login_user(username, password):
    if not username:
        return False, "Username is required."
    if not password:
        return False, "Password is required."
    conn = _db.get_connection()
    try:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
    finally:
        conn.close()
    if user is None or not check_password_hash(user["password"], password):
        return False, "Invalid username or password."
    return True, user


def create_session(user):
    session.clear()
    session["user_id"]  = user["id"]
    session["username"] = user["username"]
    session.permanent   = False


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def logout_user():
    session.clear()
