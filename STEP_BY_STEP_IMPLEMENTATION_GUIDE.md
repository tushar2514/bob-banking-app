# Banking Web Application — Step-by-Step Implementation Guide

> **Stack:** HTML · Bootstrap · Python Flask · SQLite

---

## 1. Environment Setup

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install flask werkzeug pytest
```

---

## 2. Backend Implementation

### database.py
- `get_connection()` — opens SQLite with `Row` factory
- `init_db()` — creates `users` and `accounts` tables
- `seed_db()` — inserts demo user `john/password123` with £1,000

### auth.py
- `login_user(username, password)` — returns `(bool, result)`
- `create_session(user)` — writes `user_id`/`username` to session
- `login_required` decorator — guards protected routes
- `logout_user()` — clears session

### account.py
- `get_balance(user_id)` — reads balance
- `deposit(user_id, amount)` — atomic increment
- `withdraw(user_id, amount)` — atomic decrement with overdraft check

### app.py
- Flask app with `template_folder` pointing to `FRONTEND/templates/`
- Routes: `/`, `/login`, `/logout`, `/dashboard`, `/deposit`, `/withdraw`
- Flash messages, 404 and 500 error handlers

---

## 3. Frontend Templates

- `base.html` — Bootstrap navbar + flash message block
- `login.html` — centred login card
- `dashboard.html` — balance display + action buttons
- `deposit.html` / `withdraw.html` — amount forms
- `error.html` — generic error page

---

## 4. Validation Rules

| Operation | Rule | On Failure |
|---|---|---|
| Login | Non-empty credentials matching DB | Flash error |
| Deposit | Numeric, > 0 | Flash error, 400 |
| Withdraw | Numeric, > 0, ≤ balance | Flash error, 400 |

---

## 5. Running Tests

```powershell
pytest tests/ -v
```

---

## 6. Local Deployment

```powershell
cd BACKEND
python app.py
# Open http://127.0.0.1:5000
```
