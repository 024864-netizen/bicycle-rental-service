
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response

from app.api.deps import BicycleRepository, RentalRepository
from app.errors import AppError, Problem
from app.schemas.bicycle import (
    BicycleCreate,
    BicycleUpdate,
    BicyclePublic,
    BicycleQuery,
    BicyclePage,
)
from app.schemas.rental import RentalPublic
from app.services.bicycle import BicycleService
from app.services.rental import RentalService


router = APIRouter(prefix="/bicycles", tags=["Bicycles"])


def problem_response(description: str) -> dict:
    return {
        "description": description,
        "content": {
            "application/problem+json": {
                "schema": Problem.model_json_schema(),
            },
        },
    }


PROBLEM_422 = problem_response("Validation error")
PROBLEM_404 = problem_response("Bicycle not found")
PROBLEM_409 = problem_response("Resource conflict")
PROBLEM_400 = problem_response("Invalid request")


def get_service(repo: BicycleRepository) -> BicycleService:
    return BicycleService(repo)


Service = Annotated[BicycleService, Depends(get_service)]


def get_rental_service(repo: RentalRepository) -> RentalService:
    return RentalService(repo)


RentalServiceDep = Annotated[
    RentalService,
    Depends(get_rental_service),
]


def bicycle_not_found() -> AppError:
    return AppError(
        status=404,
        code="RESOURCE_NOT_FOUND",
        title="Resource not found",
        detail="Bicycle not found",
    )


@router.get(
    "/",
    response_model=BicyclePage,
    summary="List bicycles",
    description=(
        "Returns a paginated list of bicycles. "
        "Supports filtering by brand, year and availability, "
        "as well as sorting."
    ),
    responses={422: PROBLEM_422},
)
async def list_bicycles(
    service: Service,
    query: Annotated[BicycleQuery, Query()],
) -> BicyclePage:
    items, total = await service.list_bicycles(
        brand=query.brand,
        year=query.year,
        is_available=query.is_available,
        sort=query.sort,
        limit=query.limit,
        offset=query.offset,
    )

    return BicyclePage(
        items=items,
        total=total,
        limit=query.limit,
        offset=query.offset,
    )


@router.get(
    "/{bicycle_id}",
    response_model=BicyclePublic,
    summary="Get bicycle",
    description="Returns detailed information about a bicycle by its ID.",
    responses={404: PROBLEM_404, 422: PROBLEM_422},
)
async def get_bicycle(
    bicycle_id: Annotated[int, Path(ge=1, le=2147483647)],
    service: Service,
) -> BicyclePublic:
    item = await service.get_bicycle(bicycle_id)

    if item is None:
        raise bicycle_not_found()

    return item


@router.post(
    "/",
    response_model=BicyclePublic,
    status_code=201,
    summary="Create bicycle",
    description="Creates a new bicycle in the catalog.",
    responses={409: PROBLEM_409, 422: PROBLEM_422},
)
async def create_bicycle(
    data: BicycleCreate,
    service: Service,
    response: Response,
) -> BicyclePublic:
    try:
        bicycle_data = data.model_dump(exclude={"description"})
        item = await service.create_bicycle(bicycle_data)

    except ValueError as exc:
        raise AppError(
            status=409,
            code="RESOURCE_CONFLICT",
            title="Resource conflict",
            detail=str(exc),
            extra={"resource": "bicycle", "reason": str(exc)},
        ) from exc

    response.headers["Location"] = f"/api/v1/bicycles/{item.id}"
    return item


@router.patch(
    "/{bicycle_id}",
    response_model=BicyclePublic,
    summary="Update bicycle",
    description="Updates the specified fields of an existing bicycle.",
    responses={
        400: PROBLEM_400,
        404: PROBLEM_404,
        422: PROBLEM_422,
    },
)
async def update_bicycle(
    bicycle_id: Annotated[int, Path(ge=1, le=2147483647)],
    data: BicycleUpdate,
    service: Service,
) -> BicyclePublic:
    fields = data.model_dump(
        exclude_unset=True,
        exclude={"description"},
    )

    if not fields:
        raise HTTPException(status_code=400, detail="Empty request body")

    item = await service.update_bicycle(bicycle_id, fields)

    if item is None:
        raise bicycle_not_found()

    return item


@router.delete(
    "/{bicycle_id}",
    status_code=204,
    summary="Delete bicycle",
    description="Deletes a bicycle from the catalog by its ID.",
    responses={404: PROBLEM_404, 422: PROBLEM_422},
)
async def delete_bicycle(
    bicycle_id: Annotated[int, Path(ge=1, le=2147483647)],
    service: Service,
) -> None:
    deleted = await service.delete_bicycle(bicycle_id)

    if not deleted:
        raise bicycle_not_found()


@router.get(
    "/{bicycle_id}/rentals",
    response_model=list[RentalPublic],
    summary="List bicycle rentals",
    description="Returns all rentals associated with the specified bicycle.",
    responses={404: PROBLEM_404, 422: PROBLEM_422},
)
async def list_bicycle_rentals(
    bicycle_id: Annotated[int, Path(ge=1, le=2147483647)],
    service: Service,
    rental_service: RentalServiceDep,
) -> list[RentalPublic]:
    bicycle = await service.get_bicycle(bicycle_id)

    if bicycle is None:
        raise bicycle_not_found()

    return await rental_service.list_rentals_by_bicycle(bicycle_id)
