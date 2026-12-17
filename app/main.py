
import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from email.utils import format_datetime
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.routing import APIRoute
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import DBAPIError, SQLAlchemyError

from app.core.config import settings
from app.api import bicycles, bicycles_v2, customers, rentals, auth, reference
from app.errors import AppError, problem_response


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

V1_SUNSET = datetime(2027, 1, 15, 0, 0, 0, tzinfo=timezone.utc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.info("Application started")
    yield
    logging.info("Application stopped")


TAGS_METADATA = [
    {
        "name": "Authentication",
        "description": "Registration, login, logout and token management.",
    },
    {
        "name": "Bicycles",
        "description": "Bicycle catalog, search and management.",
    },
    {
        "name": "Bicycles v2",
        "description": "Version 2 of the bicycle catalog API.",
    },
    {
        "name": "Customers",
        "description": "Customer registration and management.",
    },
    {
        "name": "Rentals",
        "description": "Bicycle rental creation, updates and returns.",
    },
]


def custom_generate_unique_id(route: APIRoute) -> str:
    tag = route.tags[0] if route.tags else "api"
    tag = tag.lower().replace(" ", "_")
    return f"{tag}_{route.name}"


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "Bicycle Rental Service API. "
        "Provides authentication, bicycle catalog, "
        "customer management and rental operations."
    ),
    servers=[
        {
            "url": "http://localhost:8000",
            "description": "Local development server",
        },
    ],
    openapi_tags=TAGS_METADATA,
    generate_unique_id_function=custom_generate_unique_id,
    lifespan=lifespan,
)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
        tags=app.openapi_tags,
        servers=app.servers,
    )

    problem_schema = {
        "type": "object",
        "properties": {
            "type": {"type": "string"},
            "title": {"type": "string"},
            "status": {"type": "integer"},
            "detail": {"type": "string"},
            "instance": {"type": "string"},
            "code": {"type": "string"},
            "request_id": {"type": "string"},
        },
        "required": ["type", "title", "status", "detail"],
    }

    schemas = schema.setdefault("components", {}).setdefault("schemas", {})

    if "Problem" in schemas:
        problem_schema = {"$ref": "#/components/schemas/Problem"}

    for path_item in schema.get("paths", {}).values():
        for operation in path_item.values():
            if not isinstance(operation, dict):
                continue

            responses = operation.get("responses", {})

            for status_code, response in responses.items():
                if not status_code.isdigit() or int(status_code) < 400:
                    continue

                content = response.setdefault("content", {})
                old_content = content.pop("application/json", None)

                if "application/problem+json" not in content:
                    content["application/problem+json"] = {
                        "schema": problem_schema,
                    }

                if old_content and "schema" in old_content:
                    old_schema = old_content["schema"]

                    if old_schema.get("$ref", "").endswith("/Problem"):
                        content["application/problem+json"]["schema"] = old_schema

    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi


@app.middleware("http")
async def request_middleware(request: Request, call_next):
    request_id = str(uuid4())
    request.state.request_id = request_id
    start = time.perf_counter()

    if request.url.path.startswith("/api/v1/bicycles"):
        if datetime.now(timezone.utc) >= V1_SUNSET:
            response = problem_response(
                request=request,
                status=410,
                code="API_VERSION_SUNSET",
                title="API version retired",
                detail="API v1 bicycles endpoints are no longer available.",
                extra={"successor": "/api/v2/bicycles"},
            )
        else:
            response = await call_next(request)
            response.headers["Deprecation"] = "true"
            response.headers["Sunset"] = format_datetime(
                V1_SUNSET,
                usegmt=True,
            )
    else:
        response = await call_next(request)

    elapsed = (time.perf_counter() - start) * 1000

    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{elapsed:.2f}"

    logger.info(
        "request_id=%s method=%s path=%s status=%s duration_ms=%.2f",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        elapsed,
    )

    return response


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    logger.warning(
        "request_id=%s code=%s detail=%s",
        getattr(request.state, "request_id", "unknown"),
        exc.code,
        exc.detail,
    )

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


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(
    request: Request,
    exc: StarletteHTTPException,
):
    return problem_response(
        request=request,
        status=exc.status_code,
        code=f"HTTP_{exc.status_code}",
        title="HTTP error",
        detail=str(exc.detail),
        headers=exc.headers,
    )


@app.exception_handler(Exception)
async def unexpected_error_handler(
    request: Request,
    exc: Exception,
):
    request_id = getattr(request.state, "request_id", "unknown")

    if isinstance(exc, (DBAPIError, SQLAlchemyError)):
        logger.exception(
            "request_id=%s database error",
            request_id,
        )
        return problem_response(
            request=request,
            status=503,
            code="DATABASE_UNAVAILABLE",
            title="Database unavailable",
            detail="The database service is temporarily unavailable.",
            headers={"Retry-After": "30"},
        )

    logger.exception(
        "request_id=%s unexpected error",
        request_id,
    )
    return problem_response(
        request=request,
        status=500,
        code="INTERNAL_ERROR",
        title="Internal server error",
        detail="An unexpected error occurred.",
    )


@app.get("/health", include_in_schema=False)
async def health() -> dict[str, str]:
    return {"status": "ok"}


# API v1
app.include_router(
    bicycles.router,
    prefix="/api/v1",
    deprecated=True,
)
app.include_router(customers.router, prefix="/api/v1")
app.include_router(rentals.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")

# API v2
app.include_router(bicycles_v2.router, prefix="/api/v2")
app.include_router(reference.router, prefix="/api/v1")
