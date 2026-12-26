"""Shapes of the JSON that the API accepts and returns."""
from datetime import date, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class Status(str, Enum):
    pending = "pending"
    in_progress = "in_progress"
    done = "done"


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TaskInput(BaseModel):
    """Request body for creating (POST) and replacing (PUT) a task."""

    model_config = ConfigDict(
        extra="forbid",             # reject misspelled or unknown fields
        str_strip_whitespace=True,  # so a title of only spaces counts as empty
        json_schema_extra={
            "example": {
                "title": "Finish API project",
                "description": "Write the tests and the user guide",
                "status": "pending",
                "priority": "high",
                "due_date": "2027-01-15",
            }
        },
    )

    title: str = Field(min_length=1, max_length=100, description="Short name of the task")
    description: str = Field(default="", max_length=500, description="Extra details")
    status: Status = Status.pending
    priority: Priority = Priority.medium
    due_date: Optional[date] = Field(default=None, description="Format: YYYY-MM-DD")


class Task(BaseModel):
    """A task as returned by the API."""

    id: int
    title: str
    description: str
    status: Status
    priority: Priority
    due_date: Optional[date]
    created_at: datetime
    updated_at: datetime


class ErrorDetail(BaseModel):
    code: str = Field(description="Machine-readable error name")
    message: str = Field(description="Human-readable explanation")
    fields: Optional[dict[str, str]] = Field(
        default=None, description="Problem per field (validation errors only)"
    )


class ErrorResponse(BaseModel):
    """Every error from this API has this shape."""

    error: ErrorDetail
