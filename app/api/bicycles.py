
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, Query

from app.api.deps import BicycleRepository, RentalRepository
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


def get_service(repo: BicycleRepository) -> BicycleService:
    return BicycleService(repo)


Service = Annotated[BicycleService, Depends(get_service)]


def get_rental_service(repo: RentalRepository) -> RentalService:
    return RentalService(repo)


RentalServiceDep = Annotated[RentalService, Depends(get_rental_service)]


@router.get("/", response_model=BicyclePage)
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
    responses={404: {"description": "Велосипед не знайдено"}},
)
async def get_bicycle(bicycle_id: int, service: Service) -> BicyclePublic:
    item = await service.get_bicycle(bicycle_id)
    if item is None:
        raise HTTPException(404, "Велосипед не знайдено")
    return item


@router.post(
    "/",
    response_model=BicyclePublic,
    status_code=201,
    responses={409: {"description": "Конфлікт: велосипед уже існує"}},
)
async def create_bicycle(
    data: BicycleCreate,
    service: Service,
    response: Response,
) -> BicyclePublic:
    try:
        item = await service.create_bicycle(data.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    response.headers["Location"] = f"/api/v1/bicycles/{item.id}"
    return item


@router.patch(
    "/{bicycle_id}",
    response_model=BicyclePublic,
    responses={
        400: {"description": "Порожнє тіло запиту"},
        404: {"description": "Велосипед не знайдено"},
    },
)
async def update_bicycle(
    bicycle_id: int,
    data: BicycleUpdate,
    service: Service,
) -> BicyclePublic:
    fields = data.model_dump(exclude_unset=True)
    if not fields:
        raise HTTPException(400, "Порожнє тіло запиту")

    item = await service.update_bicycle(bicycle_id, fields)
    if item is None:
        raise HTTPException(404, "Велосипед не знайдено")
    return item


@router.delete(
    "/{bicycle_id}",
    status_code=204,
)
async def delete_bicycle(bicycle_id: int, service: Service) -> None:
    if not await service.delete_bicycle(bicycle_id):
        raise HTTPException(404, "Велосипед не знайдено")
    return None


@router.get(
    "/{bicycle_id}/rentals",
    response_model=list[RentalPublic],
    responses={404: {"description": "Велосипед не знайдено"}},
)
async def list_bicycle_rentals(
    bicycle_id: int,
    service: Service,
    rental_service: RentalServiceDep,
) -> list[RentalPublic]:
    bicycle = await service.get_bicycle(bicycle_id)

    if bicycle is None:
        raise HTTPException(status_code=404, detail="Велосипед не знайдено")

    return await rental_service.list_rentals_by_bicycle(bicycle_id)
