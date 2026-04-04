# Finance Data Processing and Access Control Backend

A production-grade REST API for financial record management with JWT authentication, role-based access control, and dashboard analytics.

---

## Table of Contents

- [Live Demo](#live-demo)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [Architecture](#architecture)
- [Database Schema](#database-schema)
- [Access Control](#access-control)
- [API Endpoints](#api-endpoints)
- [Getting Started](#getting-started)
- [Running Tests](#running-tests)
- [Sample Requests](#sample-requests)
- [Project Structure](#project-structure)

---

## Live Demo

The API is deployed on **Render** (free tier) backed by **Supabase** PostgreSQL.

| | URL |
|---|---|
| **Swagger UI** | https://finance-data-api-ojfw.onrender.com/api/v1/docs |
| **ReDoc** | https://finance-data-api-ojfw.onrender.com/api/v1/redoc |
| **Health Check** | https://finance-data-api-ojfw.onrender.com/health |

### Default Admin Credentials
| Field | Value |
|---|---|
| Email | `admin@financeapp.com` |
| Password | `Admin@123456` |

> **Note — Cold Start:** This service runs on Render's free tier, which spins down after 15 minutes of inactivity. The first request after idle may take **50 seconds or more** to respond while the server wakes up. Subsequent requests will be fast.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12+ |
| Framework | FastAPI (async) |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Authentication | JWT via `python-jose` |
| Password Hashing | `bcrypt` |
| Validation | Pydantic v2 |
| Rate Limiting | SlowAPI |
| Testing | pytest-asyncio + httpx + SQLite (in-memory) |
| Container | Docker |

---

## Features

- **JWT Authentication** — secure token-based login with expiry
- **Role-Based Access Control** — three roles with enforced permissions
- **Financial Records** — full CRUD with filtering, search, and pagination
- **Dashboard Analytics** — income/expense summary, category totals, monthly trends
- **Soft Deletes** — records and users are never hard-deleted
- **Rate Limiting** — 60 req/min globally, 10 req/min on login
- **Swagger UI** — fully interactive API documentation
- **Automated Tests** — 16 tests covering all features and access rules

---

## Architecture

```
Request → Route → Controller → Service → Database
                     ↑
              Auth + RBAC Dependency
```

| Layer | Responsibility |
|---|---|
| **Routes** | Register HTTP endpoints, apply dependencies |
| **Controllers** | Handle request/response, call services |
| **Services** | Business logic, database queries |
| **Models** | SQLAlchemy ORM table definitions |
| **Schemas** | Pydantic request validation and response shapes |
| **Core** | JWT, password hashing, RBAC guards |

---

## Database Schema

```
users
├── id              UUID (Primary Key)
├── email           VARCHAR(255) — unique
├── username        VARCHAR(100) — unique
├── hashed_password VARCHAR(255)
├── role            ENUM: viewer | analyst | admin
├── is_active       BOOLEAN (default: true)
├── is_deleted      BOOLEAN (default: false) — soft delete
├── created_at      TIMESTAMPTZ
└── updated_at      TIMESTAMPTZ

financial_records
├── id              UUID (Primary Key)
├── user_id         UUID → FK to users.id
├── amount          NUMERIC(15, 2)
├── type            ENUM: income | expense
├── category        VARCHAR(100)
├── date            DATE
├── notes           TEXT (optional)
├── is_deleted      BOOLEAN (default: false) — soft delete
├── created_at      TIMESTAMPTZ
└── updated_at      TIMESTAMPTZ
```

**Relationship:** One User → Many Financial Records

---

## Access Control

| Action | Viewer | Analyst | Admin |
|---|:---:|:---:|:---:|
| Login | ✅ | ✅ | ✅ |
| View own records | ✅ | ✅ | ✅ |
| View all records | ❌ | ❌ | ✅ |
| Create records | ❌ | ✅ | ✅ |
| Update records | ❌ | ✅ | ✅ |
| Delete records | ❌ | ❌ | ✅ |
| Dashboard summary | ✅ | ✅ | ✅ |
| Dashboard analytics | ❌ | ✅ | ✅ |
| Manage users | ❌ | ❌ | ✅ |

---

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/login` | Login and get JWT token |

### Users
| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/api/v1/users/me` | All | Get own profile |
| POST | `/api/v1/users/` | Admin | Create a user |
| GET | `/api/v1/users/` | Admin | List all users |
| GET | `/api/v1/users/{id}` | Admin | Get user by ID |
| PATCH | `/api/v1/users/{id}` | Admin | Update user |
| DELETE | `/api/v1/users/{id}` | Admin | Soft delete user |

### Financial Records
| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/v1/records/` | Analyst, Admin | Create a record |
| GET | `/api/v1/records/` | All | List records (with filters) |
| GET | `/api/v1/records/{id}` | All | Get single record |
| PATCH | `/api/v1/records/{id}` | Analyst, Admin | Update a record |
| DELETE | `/api/v1/records/{id}` | Admin | Soft delete a record |

**Available filters:** `type`, `category`, `date_from`, `date_to`, `search`, `page`, `page_size`

### Dashboard
| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/api/v1/dashboard/summary` | All | Income, expenses, net balance |
| GET | `/api/v1/dashboard/analytics` | Analyst, Admin | Full analytics bundle |
| GET | `/api/v1/dashboard/categories` | Analyst, Admin | Category-wise totals |
| GET | `/api/v1/dashboard/trends` | Analyst, Admin | Monthly income vs expenses |
| GET | `/api/v1/dashboard/recent` | All | Recent transactions |

### System
| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Server health check |

---

## Getting Started

### Prerequisites

- Python 3.12+
- Docker

### Step 1 — Clone and configure

```bash
git clone <repository-url>
cd finance-data-processing
cp .env.example .env
```

### Step 2 — Start everything

```bash
./runall.sh
```

This will:
1. Start a PostgreSQL Docker container
2. Create a Python virtual environment
3. Install all dependencies
4. Start the FastAPI server
5. Create the default admin account

### Step 3 — Open Swagger UI

```
http://localhost:8000/api/v1/docs
```

### Default Admin Account

| Field | Value |
|---|---|
| Email | `admin@financeapp.com` |
| Password | `Admin@123456` |

> Change this in production via the `.env` file.

### Stop the server

```bash
./kill.sh
```

---

## Environment Variables

Copy `.env.example` to `.env` and update as needed:

```env
DATABASE_URL       = postgresql+asyncpg://postgres:password@localhost:5433/finance_db
JWT_SECRET_KEY     = your-secret-key-min-32-chars
ACCESS_TOKEN_EXPIRE_MINUTES = 30
RATE_LIMIT_PER_MINUTE       = 60
FIRST_ADMIN_EMAIL  = admin@financeapp.com
FIRST_ADMIN_PASSWORD = Admin@123456
```

---

## Running Tests

Tests use an in-memory SQLite database — no running server or Docker required.

```bash
# Activate the virtual environment first
source .venv/bin/activate

# Run all tests
pytest tests/ -v
```

**Test results:**
```
tests/test_auth.py::test_login_success                 PASSED
tests/test_auth.py::test_login_wrong_password          PASSED
tests/test_auth.py::test_login_unknown_email           PASSED
tests/test_auth.py::test_protected_route_without_token PASSED
tests/test_auth.py::test_get_me                        PASSED
tests/test_dashboard.py::test_summary                  PASSED
tests/test_dashboard.py::test_viewer_can_see_summary   PASSED
tests/test_dashboard.py::test_viewer_cannot_see_analytics PASSED
tests/test_dashboard.py::test_category_totals          PASSED
tests/test_dashboard.py::test_recent_transactions      PASSED
tests/test_records.py::test_analyst_can_create_record  PASSED
tests/test_records.py::test_viewer_cannot_create_record PASSED
tests/test_records.py::test_list_records_returns_only_own PASSED
tests/test_records.py::test_filter_by_type             PASSED
tests/test_records.py::test_soft_delete                PASSED
tests/test_records.py::test_invalid_amount_rejected    PASSED

16 passed in ~14s
```

---

## Sample Requests

### Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=admin@financeapp.com&password=Admin@123456&grant_type=password"
```
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Create a Financial Record
```bash
curl -X POST http://localhost:8000/api/v1/records/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": "5000.00",
    "type": "income",
    "category": "Salary",
    "date": "2024-03-01",
    "notes": "March salary"
  }'
```
```json
{
  "id": "02c5f2c3-e23c-4f30-8da5-060fb6b1e5ca",
  "user_id": "7360840d-3c6a-4ec4-9844-80446abb0355",
  "amount": "5000.00",
  "type": "income",
  "category": "Salary",
  "date": "2024-03-01",
  "notes": "March salary",
  "created_at": "2024-03-01T09:00:00Z",
  "updated_at": "2024-03-01T09:00:00Z"
}
```

### Dashboard Summary
```bash
curl http://localhost:8000/api/v1/dashboard/summary \
  -H "Authorization: Bearer <token>"
```
```json
{
  "total_income": "5000.00",
  "total_expenses": "1200.00",
  "net_balance": "3800.00",
  "total_records": 2
}
```

### Filter Records
```bash
curl "http://localhost:8000/api/v1/records/?type=expense&category=Rent&page=1&page_size=10" \
  -H "Authorization: Bearer <token>"
```
```json
{
  "total": 1,
  "page": 1,
  "page_size": 10,
  "items": [...]
}
```

---

## Project Structure

```
.
├── app/
│   ├── main.py                      # App factory, startup, middleware
│   ├── config/
│   │   └── settings.py              # Environment configuration
│   ├── db/
│   │   └── session.py               # Async engine and session dependency
│   ├── models/
│   │   ├── base.py                  # SQLAlchemy declarative base
│   │   ├── user.py                  # User model
│   │   ├── financial_record.py      # Financial record model
│   │   └── types.py                 # Cross-database UUID type
│   ├── schemas/
│   │   ├── auth.py                  # Login and token schemas
│   │   ├── user.py                  # User request/response schemas
│   │   ├── financial_record.py      # Record schemas and filters
│   │   └── dashboard.py             # Dashboard response schemas
│   ├── services/
│   │   ├── auth_service.py          # Authentication logic
│   │   ├── user_service.py          # User CRUD operations
│   │   ├── record_service.py        # Record CRUD operations
│   │   └── dashboard_service.py     # Analytics queries
│   ├── controllers/
│   │   ├── auth_controller.py       # Auth request handling
│   │   ├── user_controller.py       # User request handling
│   │   ├── record_controller.py     # Record request handling
│   │   └── dashboard_controller.py  # Dashboard request handling
│   ├── routes/
│   │   ├── auth.py                  # Auth endpoints
│   │   ├── users.py                 # User endpoints
│   │   ├── records.py               # Record endpoints
│   │   └── dashboard.py             # Dashboard endpoints
│   ├── core/
│   │   ├── security.py              # JWT encode/decode, bcrypt
│   │   ├── exceptions.py            # Custom exceptions and handlers
│   │   └── dependencies.py          # Auth and RBAC FastAPI dependencies
│   ├── middleware/
│   │   └── rate_limit.py            # SlowAPI rate limiter
│   └── utils/
│       └── pagination.py            # Pagination dependency
├── tests/
│   ├── conftest.py                  # Fixtures and test database setup
│   ├── test_auth.py                 # Authentication tests
│   ├── test_records.py              # Financial record tests
│   └── test_dashboard.py            # Dashboard tests
├── alembic/
│   ├── env.py                       # Alembic async configuration
│   └── script.py.mako               # Migration template
├── alembic.ini                      # Alembic settings
├── docker-compose.yml               # Docker services definition
├── Dockerfile                       # API container image
├── requirements.txt                 # Python dependencies
├── pytest.ini                       # Test configuration
├── runall.sh                        # Start all services
├── kill.sh                          # Stop all services
└── .env.example                     # Environment variable template
```

---

## HTTP Status Codes

| Code | Meaning |
|---|---|
| `200` | Success |
| `201` | Resource created |
| `204` | Deleted successfully |
| `401` | Authentication required or failed |
| `403` | Insufficient permissions |
| `404` | Resource not found |
| `409` | Conflict (duplicate email or username) |
| `422` | Validation error — check request body |
| `429` | Rate limit exceeded |

---

## Design Decisions

| Decision | Reason |
|---|---|
| Async SQLAlchemy | Non-blocking database I/O for better performance under load |
| Soft deletes | Audit trail preservation — data can be recovered if needed |
| UUID primary keys | No sequential ID leakage, safe for public APIs |
| Layered architecture | Each layer has a single responsibility, easier to test and maintain |
| SQLite for tests | Zero infrastructure required to run the test suite |
| Lazy engine creation | Prevents driver import errors when asyncpg is not installed |
| bcrypt over passlib | passlib is unmaintained and incompatible with Python 3.13+ |
