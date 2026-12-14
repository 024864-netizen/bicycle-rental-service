
import logging
import time
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request

from app.core.config import settings
from app.api import bicycles, customers, rentals, auth

logging.basicConfig(level=logging.INFO)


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
    start = time.perf_counter()

    response = await call_next(request)

    elapsed = (time.perf_counter() - start) * 1000
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{elapsed:.2f}"

    logging.info(
        "%s %s %.2f ms",
        request.method,
        request.url.path,
        elapsed,
    )
    return response


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(bicycles.router, prefix="/api/v1")
app.include_router(customers.router, prefix="/api/v1")
app.include_router(rentals.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
