# Banking Web Application — Implementation Plan

> **Document Type:** High-Level Planning
> **Stack:** HTML · Bootstrap · Python Flask · SQLite

---

## 1. Solution Overview

### 1.1 Objective
Deliver a lightweight, browser-based banking application for customer login, balance viewing, and fund transactions.

### 1.2 Scope

| In Scope | Out of Scope |
|---|---|
| Customer login / logout | Admin portal |
| View account balance | Multi-currency support |
| Deposit funds | Inter-bank transfers |
| Withdraw funds | Loan or credit management |

### 1.3 Functional Requirements

1. Login with username and password
2. Dashboard showing current balance
3. Deposit positive monetary amounts
4. Withdraw amounts up to available balance
5. Logout to terminate session

### 1.4 Non-Functional Requirements

| Category | Requirement |
|---|---|
| Security | Hashed passwords; session invalidated on logout |
| Reliability | Atomic transactions for all fund operations |
| Portability | SQLite file-based; no external DB server needed |

---

## 2. Architecture

```
Browser (HTML+Bootstrap) → Flask Backend → SQLite DB
```

---

## 3. Folder Structure

```
Banking-application/
├── FRONTEND/templates/   HTML pages
├── BACKEND/              Python Flask app + SQLite
├── tests/                Unit and integration tests
├── requirements.txt
└── README.md
```

---

## 4. Module Breakdown

| Module | Responsibility |
|---|---|
| `database.py` | Connection factory, schema init, seed data |
| `auth.py` | Login validation, session management, logout |
| `account.py` | Balance read, deposit, withdrawal |
| `app.py` | Routes, flash messages, error handlers |

---

## 5. Implementation Roadmap

| Phase | Deliverables | Effort |
|---|---|---|
| 1 | Project setup, Flask skeleton, SQLite init | 0.5 day |
| 2 | Authentication | 1 day |
| 3 | Dashboard | 0.5 day |
| 4 | Deposit & Withdrawal | 1 day |
| 5 | UI polish | 0.5 day |
| 6 | Testing | 0.5 day |

**Total: ~4 development days**
