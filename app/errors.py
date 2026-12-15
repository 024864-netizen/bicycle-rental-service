
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AppError(Exception):
    status: int
    code: str
    title: str
    detail: str
    type: str = "about:blank"
    headers: dict[str, str] = field(default_factory=dict)
    extra: dict[str, Any] = field(default_factory=dict)


ERROR_CATALOG = {
    "RESOURCE_NOT_FOUND": {
        "status": 404,
        "title": "Resource not found",
    },
    "USER_NOT_FOUND": {
        "status": 404,
        "title": "User not found",
    },
    "FORBIDDEN": {
        "status": 403,
        "title": "Forbidden",
    },
    "VALIDATION_ERROR": {
        "status": 422,
        "title": "Validation error",
    },
    "NO_AVAILABLE_BICYCLES": {
        "status": 409,
        "title": "No available bicycles",
    },
    "RESOURCE_CONFLICT": {
    "status": 409,
    "title": "Resource conflict",
    },
    "DATABASE_UNAVAILABLE": {
        "status": 503,
        "title": "Database unavailable",
    },
    "INTERNAL_ERROR": {
        "status": 500,
        "title": "Internal server error",
    },
}


def problem_response(
    request,
    status: int,
    code: str,
    title: str,
    detail: str,
    extra: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
):
    from fastapi.responses import JSONResponse

    request_id = getattr(request.state, "request_id", "unknown")

    body = {
        "type": "about:blank",
        "title": title,
        "status": status,
        "detail": detail,
        "instance": request.url.path,
        "code": code,
        "request_id": request_id,
    }

    if extra:
        body.update(extra)

    response_headers = dict(headers or {})
    response_headers["X-Request-ID"] = request_id

    return JSONResponse(
        status_code=status,
        content=body,
        headers=response_headers,
        media_type="application/problem+json",
    )
