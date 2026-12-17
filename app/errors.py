
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, ConfigDict


class Problem(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: str = "about:blank"
    title: str
    status: int | None = None
    detail: str | None = None
    instance: str | None = None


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
        "fields": [],
    },
    "USER_NOT_FOUND": {
        "status": 404,
        "title": "User not found",
        "fields": [],
    },
    "FORBIDDEN": {
        "status": 403,
        "title": "Forbidden",
        "fields": [],
    },
    "VALIDATION_ERROR": {
        "status": 422,
        "title": "Validation error",
        "fields": ["errors"],
    },
    "NO_AVAILABLE_BICYCLES": {
        "status": 409,
        "title": "No available bicycles",
        "fields": ["bicycle_id", "available_count"],
    },
    "RESOURCE_CONFLICT": {
        "status": 409,
        "title": "Resource conflict",
        "fields": ["resource", "reason"],
    },
    "DATABASE_UNAVAILABLE": {
        "status": 503,
        "title": "Database unavailable",
        "fields": [],
    },
    "INTERNAL_ERROR": {
        "status": 500,
        "title": "Internal server error",
        "fields": [],
    },
}


def problem(
    request,
    status: int,
    title: str,
    *,
    type: str = "about:blank",
    detail: str | None = None,
    **extensions: Any,
):
    from fastapi.responses import JSONResponse

    request_id = getattr(request.state, "request_id", "unknown")

    body = Problem(
        type=type,
        title=title,
        status=status,
        detail=detail,
        instance=request.url.path,
        **extensions,
    ).model_dump(exclude_none=True)

    body["request_id"] = request_id

    return JSONResponse(
        status_code=status,
        content=body,
        media_type="application/problem+json",
        headers={"X-Request-ID": request_id},
    )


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
