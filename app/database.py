"""SQLite connection handling and table setup.

The database is a single file, so there is no database server to install.
"""
import os
import sqlite3
from typing import Iterator

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status      TEXT NOT NULL DEFAULT 'pending',
    priority    TEXT NOT NULL DEFAULT 'medium',
    due_date    TEXT,
    created_at  TEXT NOT NULL,
    updated_at  TEXT NOT NULL
)
"""


def database_path() -> str:
    """Read the path on every call so that tests can use a temporary file."""
    return os.getenv("TASKS_DB", "tasks.db")


def init_db() -> None:
    """Create the tasks table if it does not exist yet."""
    connection = sqlite3.connect(database_path())
    with connection:
        connection.execute(SCHEMA)
    connection.close()


def get_db() -> Iterator[sqlite3.Connection]:
    """Give each request its own connection and always close it afterwards."""
    # FastAPI may open and use the connection on different worker threads.
    connection = sqlite3.connect(database_path(), check_same_thread=False)
    connection.row_factory = sqlite3.Row  # lets us turn rows into dicts
    try:
        yield connection
    finally:
        connection.close()
