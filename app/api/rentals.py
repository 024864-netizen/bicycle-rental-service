
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, Header

from app.api.deps import (
    RentalRepository,
    CurrentUser,
)
from app.errors import AppError
from app.models.user import User
from app.schemas.rental import RentalCreate, RentalUpdate, RentalPublic
from app.services.rental import RentalService


router = APIRouter(prefix="/rentals", tags=["Rentals"])


def get_service(repo: RentalRepository) -> RentalService:
    return RentalService(repo)


Service = Annotated[RentalService, Depends(get_service)]


def is_staff_user(user: User) -> bool:
    return user.role in ("staff", "admin")


def rental_not_found() -> AppError:
    return AppError(
        status=404,
        code="RESOURCE_NOT_FOUND",
        title="Resource not found",
        detail="Rental not found",
    )


@router.get("/", response_model=list[RentalPublic])
async def list_rentals(
    service: Service,
    user: CurrentUser,
):
    return await service.list_rentals(
        user_id=user.id,
        is_staff=is_staff_user(user),
    )


@router.get("/{rental_id}", response_model=RentalPublic)
async def get_rental(
    rental_id: int,
    service: Service,
    user: CurrentUser,
):
    item = await service.get_rental(
        rental_id,
        user_id=user.id,
        is_staff=is_staff_user(user),
    )

    if item is None:
        raise rental_not_found()

    return item


@router.post(
    "/",
    response_model=RentalPublic,
    status_code=201,
)
async def create_rental(
    data: RentalCreate,
    service: Service,
    user: CurrentUser,
    response: Response,
    idempotency_key: Annotated[
        str, Header(alias="Idempotency-Key", min_length=1)
    ],
):
    try:
        rental_data = data.model_dump()
        rental_data["user_id"] = user.id

        item = await service.create_rental(
            rental_data,
            idempotency_key,
        )
    except ValueError as exc:
        raise AppError(
            status=409,
            code="NO_AVAILABLE_BICYCLES",
            title="No available bicycles",
            detail=str(exc),
            extra={
                "bicycle_id": rental_data.get("bicycle_id"),
                "available_count": 0,
            },
        ) from exc

    response.headers["Location"] = f"/api/v1/rentals/{item.id}"
    return item


@router.patch("/{rental_id}", response_model=RentalPublic)
async def update_rental(
    rental_id: int,
    data: RentalUpdate,
    service: Service,
    user: CurrentUser,
):
    fields = data.model_dump(exclude_unset=True)

    if not fields:
        raise HTTPException(
            status_code=400,
            detail="Empty request body",
        )

    item = await service.update_rental(
        rental_id,
        fields,
        user_id=user.id,
        is_staff=is_staff_user(user),
    )

    if item is None:
        raise rental_not_found()

    return item


@router.delete("/{rental_id}", status_code=204)
async def delete_rental(
    rental_id: int,
    service: Service,
    user: CurrentUser,
):
    deleted = await service.delete_rental(
        rental_id,
        user_id=user.id,
        is_staff=is_staff_user(user),
    )

    if not deleted:
        raise rental_not_found()

    return Response(status_code=204)