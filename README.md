# TaskFlow API

A project management REST API — a simplified Jira/Trello clone.

**Roles:** Admin · Manager · Member  
**Stack:** Python 3.11+, FastAPI, SQLAlchemy, Alembic, SQLite (local) / PostgreSQL (prod), JWT auth

---

## Running Locally (without Docker)

### 1. Clone and set up environment

```bash
git clone <repo-url>
cd taskflow

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — for local dev the default SQLite URL works out of the box
```

### 3. Run migrations

```bash
alembic upgrade head
```

### 4. Seed the database

```bash
python scripts/create_admin.py      # Creates admin@taskflow.com / admin123
python scripts/seed_categories.py   # Seeds 6 project categories
```

Both scripts are idempotent — safe to run multiple times.

### 5. Start the server

```bash
uvicorn app.main:app --reload
```

### 6. Access API docs

Open [http://localhost:8000/docs](http://localhost:8000/docs) for the interactive Swagger UI.

---

## Running with Docker

> Docker support coming soon. See `.env.example` for the PostgreSQL connection string to use when running manually against a Docker Postgres container.

---

## Migration Commands

```bash
alembic upgrade head      # Apply all pending migrations
alembic current           # Show current migration state
alembic downgrade -1      # Roll back one migration
alembic history           # List all migrations
```

---

## API Overview

| Resource    | Endpoints |
|-------------|-----------|
| Auth        | POST /auth/login, GET /auth/me |
| Users       | POST/GET /users, GET/PUT/DELETE /users/{id} (admin only) |
| Categories  | POST/GET /categories, PUT /categories/{id} |
| Projects    | POST/GET /projects, GET/PUT /projects/{id}, POST/DELETE /projects/{id}/members |
| Tasks       | POST/GET /tasks, GET/PUT/DELETE /tasks/{id}, PATCH status/assign, GET /tasks/my-tasks |
| Comments    | POST/GET /tasks/{id}/comments, DELETE /comments/{id} |

---

## Authentication

All protected endpoints require a Bearer token in the `Authorization` header:

```
Authorization: Bearer <token>
```

Get a token via `POST /auth/login`:

```json
{
  "email": "admin@taskflow.com",
  "password": "admin123"
}
```

---

## Business Rules

- Only the project creator (manager) can update a project or manage its members
- Tasks can only be assigned to project members
- Members must update task status forward-only: `todo → in_progress → in_review → done`
- Admins and Managers can set any task status
- Admin cannot deactivate their own account
- Deactivating a user does not delete their tasks or comments
- Deleting a task cascades to all its comments
