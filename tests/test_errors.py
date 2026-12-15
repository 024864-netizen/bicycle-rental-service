
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.errors import AppError, problem_response


app = FastAPI()


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request.state.request_id = "test-request-id"
    response = await call_next(request)
    response.headers["X-Request-ID"] = "test-request-id"
    return response


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return problem_response(
        request=request,
        status=exc.status,
        code=exc.code,
        title=exc.title,
        detail=exc.detail,
        extra=exc.extra,
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError,
):
    errors = [
        {
            "location": error.get("loc"),
            "message": error.get("msg"),
            "type": error.get("type"),
        }
        for error in exc.errors()
    ]

    return problem_response(
        request=request,
        status=422,
        code="VALIDATION_ERROR",
        title="Validation error",
        detail="The request contains invalid data.",
        extra={"errors": errors},
    )


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    if isinstance(exc, SQLAlchemyError):
        return problem_response(
            request=request,
            status=503,
            code="DATABASE_UNAVAILABLE",
            title="Database unavailable",
            detail="The database service is temporarily unavailable.",
            headers={"Retry-After": "30"},
        )

    logging.exception("Unexpected test error")
    return problem_response(
        request=request,
        status=500,
        code="INTERNAL_ERROR",
        title="Internal server error",
        detail="An unexpected error occurred.",
    )


@app.get("/404")
async def not_found():
    raise AppError(
        404, "RESOURCE_NOT_FOUND", "Not found", "Resource not found"
    )


@app.get("/409")
async def conflict():
    raise AppError(
        409,
        "RESOURCE_CONFLICT",
        "Conflict",
        "Already exists",
        extra={"resource": "bicycle"},
    )


@app.get("/422")
async def validation():
    raise RequestValidationError(
        [
            {
                "loc": ("body", "brand"),
                "msg": "Field required",
                "type": "missing",
            }
        ]
    )


@app.get("/503")
async def database_unavailable():
    raise SQLAlchemyError("Database connection failed")


@app.get("/410")
async def retired_version():
    raise AppError(
        410,
        "API_VERSION_SUNSET",
        "API version retired",
        "API v1 is no longer available.",
        extra={"successor": "/api/v2/bicycles"},
    )


@app.get("/500")
async def internal_error():
    raise RuntimeError("Internal test exception")


client = TestClient(app, raise_server_exceptions=False)


def check_problem(response, status, code):
    assert response.status_code == status
    assert response.headers["content-type"].startswith(
        "application/problem+json"
    )

    data = response.json()

    assert data["status"] == status
    assert data["code"] == code
    assert data["request_id"] == response.headers["x-request-id"]
    assert data["request_id"] == "test-request-id"

    return data


def test_not_found_error():
    check_problem(
        client.get("/404"),
        404,
        "RESOURCE_NOT_FOUND",
    )


def test_resource_conflict():
    data = check_problem(
        client.get("/409"),
        409,
        "RESOURCE_CONFLICT",
    )
    assert data["resource"] == "bicycle"


def test_validation_error():
    data = check_problem(
        client.get("/422"),
        422,
        "VALIDATION_ERROR",
    )
    assert "errors" in data
    assert data["errors"][0]["location"] == ["body", "brand"]


def test_database_unavailable():
    response = client.get("/503")
    data = check_problem(
        response,
        503,
        "DATABASE_UNAVAILABLE",
    )
    assert response.headers["retry-after"] == "30"
    assert "Traceback" not in response.text


def test_retired_api_version():
    data = check_problem(
        client.get("/410"),
        410,
        "API_VERSION_SUNSET",
    )
    assert data["successor"] == "/api/v2/bicycles"


def test_internal_error_does_not_expose_traceback():
    response = client.get("/500")
    check_problem(response, 500, "INTERNAL_ERROR")
    assert "Traceback" not in response.text
    assert "Internal test exception" not in response.text


def test_request_id_header_and_body_match():
    response = client.get("/404")
    assert response.headers["X-Request-ID"] == response.json()["request_id"]
