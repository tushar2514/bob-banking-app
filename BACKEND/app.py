# fmt: skip
"""
app.py — Flask application entry point.

Routes, error handlers, and application bootstrap all live here.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, flash, redirect, render_template, request, session, url_for

import account as account_module
import auth as auth_module
from database import init_db, seed_db

TEMPLATE_FOLDER = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..",
    "FRONTEND",
    "templates",
)

app = Flask(__name__, template_folder=TEMPLATE_FOLDER)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        ok, result = auth_module.login_user(username, password)
        if ok:
            auth_module.create_session(result)
            return redirect(url_for("dashboard"))
        flash(result, "danger")
        return render_template("login.html"), 200
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    auth_module.logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@auth_module.login_required
def dashboard():
    user_id = session["user_id"]
    balance = account_module.get_balance(user_id)
    return render_template("dashboard.html", balance=balance)


@app.route("/deposit", methods=["GET", "POST"])
@auth_module.login_required
def deposit():
    if request.method == "POST":
        raw = request.form.get("amount", "").strip()
        if not raw:
            flash("Amount is required.", "danger")
            return render_template("deposit.html"), 400
        try:
            amount = float(raw)
        except ValueError:
            flash("Invalid amount \u2014 please enter a number.", "danger")
            return render_template("deposit.html"), 400
        if amount <= 0:
            flash("Deposit amount must be greater than zero.", "danger")
            return render_template("deposit.html"), 400
        user_id = session["user_id"]
        try:
            _, new_balance = account_module.deposit(user_id, amount)
        except ValueError as exc:
            flash(str(exc), "danger")
            return render_template("deposit.html"), 400
        except Exception:
            flash("An unexpected error occurred. Please try again.", "danger")
            return render_template("deposit.html"), 500
        flash(f"Successfully deposited \u00a3{amount:,.2f}. New balance: \u00a3{new_balance:,.2f}.", "success")
        return redirect(url_for("dashboard"))
    return render_template("deposit.html")


@app.route("/withdraw", methods=["GET", "POST"])
@auth_module.login_required
def withdraw():
    user_id = session["user_id"]
    balance = account_module.get_balance(user_id)
    if request.method == "POST":
        raw = request.form.get("amount", "").strip()
        if not raw:
            flash("Amount is required", "danger")
            return render_template("withdraw.html", balance=balance), 400
        try:
            amount = float(raw)
        except ValueError:
            flash("Invalid amount \u2014 please enter a number.", "danger")
            return render_template("withdraw.html", balance=balance), 400
        if amount <= 0:
            flash("Amount must be greater than zero", "danger")
            return render_template("withdraw.html", balance=balance), 400
        if amount > balance:
            flash("Insufficient funds", "danger")
            return render_template("withdraw.html", balance=balance), 400
        try:
            ok, result = account_module.withdraw(user_id, amount)
        except ValueError as exc:
            flash(str(exc), "danger")
            return render_template("withdraw.html", balance=balance), 400
        except Exception:
            flash("An unexpected error occurred. Please try again.", "danger")
            return render_template("withdraw.html", balance=balance), 500
        if not ok:
            flash(result, "danger")
            return render_template("withdraw.html", balance=balance), 400
        flash(f"Successfully withdrew \u00a3{amount:,.2f}. New balance: \u00a3{result:,.2f}.", "success")
        return redirect(url_for("dashboard"))
    return render_template("withdraw.html", balance=balance)


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, message="Page not found."), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500, message="An internal error occurred."), 500


if __name__ == "__main__":
    init_db()
    seed_db()
    debug_mode = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(debug=debug_mode)
