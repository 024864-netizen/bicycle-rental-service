
import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from email.utils import format_datetime
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import DBAPIError, SQLAlchemyError

from app.core.config import settings
from app.api import bicycles, bicycles_v2, customers, rentals, auth
from app.errors import AppError, problem_response


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Дата отключения API v1
V1_SUNSET = datetime(2027, 1, 15, 0, 0, 0, tzinfo=timezone.utc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.info("Application started")
    yield
    logging.info("Application stopped")


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)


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


@app.get("/health")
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
