
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, Header

from app.api.deps import RentalRepository, get_current_user
from app.schemas.rental import RentalCreate, RentalUpdate, RentalPublic
from app.services.rental import RentalService


router = APIRouter(prefix="/rentals", tags=["Rentals"])

protected_router = APIRouter(
    prefix="/rentals",
    tags=["Protected rentals"],
    dependencies=[Depends(get_current_user)],
)


def get_service(repo: RentalRepository) -> RentalService:
    return RentalService(repo)


Service = Annotated[RentalService, Depends(get_service)]


@router.get("/", response_model=list[RentalPublic])
async def list_rentals(service: Service) -> list[RentalPublic]:
    return service.list_rentals()


@router.get(
    "/{rental_id}",
    response_model=RentalPublic,
    responses={404: {"description": "Оренду не знайдено"}},
)
async def get_rental(rental_id: int, service: Service) -> RentalPublic:
    item = service.get_rental(rental_id)
    if item is None:
        raise HTTPException(404, "Оренду не знайдено")
    return item


@protected_router.post(
    "/",
    response_model=RentalPublic,
    status_code=201,
    responses={409: {"description": "Конфлікт ключа ідемпотентності"}},
)
async def create_rental(
    data: RentalCreate,
    service: Service,
    response: Response,
    idempotency_key: Annotated[
        str, Header(alias="Idempotency-Key", min_length=1)
    ],
) -> RentalPublic:
    try:
        item = service.create_rental(
            data.model_dump(),
            idempotency_key,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        )

    response.headers["Location"] = f"/api/v1/rentals/{item['id']}"
    return item


@protected_router.patch(
    "/{rental_id}",
    response_model=RentalPublic,
    responses={
        400: {"description": "Порожнє тіло запиту"},
        404: {"description": "Оренду не знайдено"},
    },
)
async def update_rental(
    rental_id: int,
    data: RentalUpdate,
    service: Service,
) -> RentalPublic:
    fields = data.model_dump(exclude_unset=True)
    if not fields:
        raise HTTPException(400, "Порожнє тіло запиту")

    item = service.update_rental(rental_id, fields)
    if item is None:
        raise HTTPException(404, "Оренду не знайдено")
    return item


@protected_router.delete(
    "/{rental_id}",
    status_code=204,
)
async def delete_rental(rental_id: int, service: Service) -> None:
    if not service.delete_rental(rental_id):
        raise HTTPException(404, "Оренду не знайдено")
    return None
