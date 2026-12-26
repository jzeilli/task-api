"""Turns every failure into the same JSON error shape."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from .schemas import ErrorResponse

ERROR_CODES = {404: "not_found", 405: "method_not_allowed"}


def error_doc(description: str, code: str, message: str, fields: dict | None = None) -> dict:
    """Describe one error response (with an example) for the Swagger page."""
    error = {"code": code, "message": message}
    if fields:
        error["fields"] = fields
    return {
        "model": ErrorResponse,
        "description": description,
        "content": {"application/json": {"example": {"error": error}}},
    }


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        """Bad input returns 400 (FastAPI's default would be 422)."""
        fields = {}
        for problem in exc.errors():
            if problem["type"] == "json_invalid":
                fields["body"] = "Body is not valid JSON"
                continue
            # "loc" looks like ("body", "title"); drop the first part.
            name = ".".join(str(part) for part in problem["loc"][1:]) or "body"
            fields[name] = problem["msg"]
        return JSONResponse(
            status_code=400,
            content={"error": {"code": "validation_error",
                               "message": "The request is invalid",
                               "fields": fields}},
        )

    @app.exception_handler(HTTPException)
    async def handle_http_error(request: Request, exc: HTTPException):
        code = ERROR_CODES.get(exc.status_code, "error")
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": code, "message": str(exc.detail)}},
            headers=exc.headers,
        )
