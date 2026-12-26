"""CRUD endpoints for the "tasks" resource."""
import sqlite3
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Path, Response

from ..database import get_db
from ..errors import error_doc
from ..schemas import Priority, Status, Task, TaskInput

router = APIRouter(prefix="/api/v1/tasks", tags=["Tasks"])

# SQLite cannot store integers larger than this.
MAX_ID = 2**63 - 1

BAD_REQUEST = error_doc(
    "Invalid input", "validation_error", "The request is invalid",
    {"title": "Field required"},
)
NOT_FOUND = error_doc("Task does not exist", "not_found", "Task 99 was not found")


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def find_task(db: sqlite3.Connection, task_id: int) -> dict:
    """Return one task, or stop the request with 404."""
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} was not found")
    return dict(row)


@router.post("", status_code=201, response_model=Task, summary="Create a task",
             responses={400: BAD_REQUEST})
def create_task(task: TaskInput, response: Response, db: sqlite3.Connection = Depends(get_db)):
    data = task.model_dump(mode="json")  # enums and dates become plain strings
    timestamp = now()
    with db:  # commits on success, rolls back on error
        # "?" placeholders protect against SQL injection.
        cursor = db.execute(
            "INSERT INTO tasks (title, description, status, priority, due_date,"
            " created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (data["title"], data["description"], data["status"], data["priority"],
             data["due_date"], timestamp, timestamp),
        )
    # Tell the client where the new task lives.
    response.headers["Location"] = f"/api/v1/tasks/{cursor.lastrowid}"
    return find_task(db, cursor.lastrowid)


@router.get("", response_model=list[Task], summary="List tasks",
            responses={400: error_doc("Invalid filter", "validation_error",
                                      "The request is invalid",
                                      {"status": "Input should be 'pending', 'in_progress' or 'done'"})})
def list_tasks(status: Optional[Status] = None, priority: Optional[Priority] = None,
               db: sqlite3.Connection = Depends(get_db)):
    """Returns all tasks, oldest first. Both filters are optional."""
    conditions, values = [], []
    if status:
        conditions.append("status = ?")
        values.append(status.value)
    if priority:
        conditions.append("priority = ?")
        values.append(priority.value)

    query = "SELECT * FROM tasks"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    rows = db.execute(query + " ORDER BY id", values).fetchall()
    return [dict(row) for row in rows]


@router.get("/{task_id}", response_model=Task, summary="Get one task",
            responses={400: BAD_REQUEST, 404: NOT_FOUND})
def get_task(task_id: int = Path(ge=1, le=MAX_ID), db: sqlite3.Connection = Depends(get_db)):
    return find_task(db, task_id)


@router.put("/{task_id}", response_model=Task, summary="Replace a task",
            responses={400: BAD_REQUEST, 404: NOT_FOUND})
def replace_task(task: TaskInput, task_id: int = Path(ge=1, le=MAX_ID),
                 db: sqlite3.Connection = Depends(get_db)):
    """PUT replaces the whole task: omitted optional fields return to their defaults."""
    find_task(db, task_id)  # 404 if missing
    data = task.model_dump(mode="json")
    with db:
        db.execute(
            "UPDATE tasks SET title = ?, description = ?, status = ?, priority = ?,"
            " due_date = ?, updated_at = ? WHERE id = ?",
            (data["title"], data["description"], data["status"], data["priority"],
             data["due_date"], now(), task_id),
        )
    return find_task(db, task_id)


@router.delete("/{task_id}", status_code=204, summary="Delete a task",
               responses={400: BAD_REQUEST, 404: NOT_FOUND})
def delete_task(task_id: int = Path(ge=1, le=MAX_ID), db: sqlite3.Connection = Depends(get_db)):
    find_task(db, task_id)  # 404 if missing
    with db:
        db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return Response(status_code=204)
