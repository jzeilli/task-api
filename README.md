# Task API: User Guide

A small RESTful API for managing a to-do list, built with Python, FastAPI and SQLite.

## 1. Project overview

**Problem.** Students juggle deadlines from several subjects and often keep them in
chat messages, scraps of paper or memory, so tasks get forgotten or done in the wrong
order. The Task API keeps every task in one place with a status, a priority and a due
date. Any client (web page, mobile app or script) can use it to add tasks, see what is
still pending, and mark work as done.

**Primary resource:** `tasks`

| Field | Type | Required | Rules | Default |
|---|---|---|---|---|
| `id` | integer | set by server | unique | |
| `title` | string | **yes** | 1 to 100 characters, not only spaces | |
| `description` | string | no | up to 500 characters | `""` |
| `status` | string | no | `pending`, `in_progress`, `done` | `pending` |
| `priority` | string | no | `low`, `medium`, `high` | `medium` |
| `due_date` | string or null | no | `YYYY-MM-DD` | `null` |
| `created_at` | datetime | set by server | UTC | |
| `updated_at` | datetime | set by server | UTC | |

## 2. Architecture

```mermaid
flowchart LR
    C["Client<br/>(browser, Swagger UI, Postman)"] -- "HTTP request (JSON)" --> S["API Server<br/>(FastAPI + Uvicorn)"]
    S -- "SQL" --> D[("Database<br/>SQLite: tasks.db")]
    D -- "rows" --> S
    S -- "HTTP response (JSON)" --> C
```

A request is validated by the server first. Only valid data reaches the database.

## 3. Setup

You need Python 3.10 or newer and Git.

```bash
git clone https://github.com/jzeilli/task-api task-api
cd task-api

python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux (use this instead)

pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API now runs at `http://127.0.0.1:8000`. The database file `tasks.db` is created
automatically.

| Address | What it is |
|---|---|
| http://127.0.0.1:8000/docs | Swagger UI: read the reference and try every endpoint |
| http://127.0.0.1:8000/openapi.json | OpenAPI specification (a copy is in `docs/openapi.json`) |

Run the tests with:

```bash
pytest
```

## 4. Endpoints

| Method | URL | Purpose | Success | Errors |
|---|---|---|---|---|
| POST | `/api/v1/tasks` | Create a task | 201 | 400 |
| GET | `/api/v1/tasks` | List tasks (optional `?status=` and `?priority=`) | 200 | 400 |
| GET | `/api/v1/tasks/{id}` | Get one task | 200 | 400, 404 |
| PUT | `/api/v1/tasks/{id}` | Replace a task | 200 | 400, 404 |
| DELETE | `/api/v1/tasks/{id}` | Delete a task | 204 (empty body) | 400, 404 |

### Example

```bash
curl -X POST http://127.0.0.1:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Finish API project", "priority": "high", "due_date": "2027-01-15"}'
```

(These quotes work on macOS, Linux and Git Bash. On Windows PowerShell, use Swagger UI.)

Response `201 Created`:

```json
{
  "id": 1,
  "title": "Finish API project",
  "description": "",
  "status": "pending",
  "priority": "high",
  "due_date": "2027-01-15",
  "created_at": "2026-12-26T10:00:00Z",
  "updated_at": "2026-12-26T10:00:00Z"
}
```

### Errors

All errors share one shape, so a client only needs one piece of code to handle them.

`400 Bad Request` (`fields` names each problem):

```json
{"error": {"code": "validation_error", "message": "The request is invalid",
           "fields": {"title": "Field required"}}}
```

`404 Not Found`:

```json
{"error": {"code": "not_found", "message": "Task 99 was not found"}}
```

A wrong method on a valid URL returns `405` with code `method_not_allowed`.

## 5. API design choices

- **Plural nouns, no verbs in URLs.** `/tasks` names the resource; the HTTP method
  says what to do. We use `DELETE /tasks/1`, not `/deleteTask?id=1`.
- **`/api/v1` prefix.** A future `v2` can change behaviour without breaking existing clients.
- **Meaningful status codes.** 201 for created (with a `Location` header), 204 for
  deleted, 400 for bad input, 404 for a missing task.
- **400 instead of FastAPI's default 422,** to follow the common convention for bad input.
- **PUT replaces the whole task.** Optional fields you leave out return to their
  defaults, so send every field you want to keep.
- **Filtering uses query parameters** (`?status=done`) because it narrows a collection
  and does not name a new resource.
- **Unknown fields are rejected,** so a typo such as `"priorty"` is reported instead of
  silently ignored.

## 6. Project structure

```
task-api/
├── app/
│   ├── main.py          # creates the app and the OpenAPI schema
│   ├── database.py      # SQLite connection and table
│   ├── schemas.py       # request, response and error shapes
│   ├── errors.py        # one error format for everything
│   └── routers/
│       └── tasks.py     # the CRUD endpoints
├── tests/               # automated tests (each uses a temporary database)
├── docs/openapi.json    # exported API specification
└── requirements.txt
```

## 7. Limitations

There are no user accounts or authentication, and the list is returned in full (no
pagination). Both are sensible next steps before putting the API on the public internet.
