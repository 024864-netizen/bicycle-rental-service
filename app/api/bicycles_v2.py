
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Path

from app.api.deps import BicycleRepository
from app.errors import Problem
from app.schemas.bicycle import (
    BicycleQuery,
    BicycleV2Public,
    PriceV2,
)
from app.services.bicycle import BicycleService


router = APIRouter(
    prefix="/bicycles",
    tags=["Bicycles v2"],
)


def get_service(repo: BicycleRepository) -> BicycleService:
    return BicycleService(repo)


Service = Annotated[BicycleService, Depends(get_service)]


@router.get(
    "/",
    response_model=list[BicycleV2Public],
    summary="List bicycles (API v2)",
    description=(
        "Returns bicycles using the version 2 response format. "
        "The daily rental price is represented by an amount and currency."
    ),
)
async def list_bicycles_v2(
    service: Service,
    query: Annotated[BicycleQuery, Query()],
):
    items, _ = await service.list_bicycles(
        brand=query.brand,
        year=query.year,
        is_available=query.is_available,
        sort=query.sort,
        limit=query.limit,
        offset=query.offset,
    )

    return [
        BicycleV2Public(
            id=item.id,
            brand=item.brand,
            model=item.model,
            year=item.year,
            price=PriceV2(
                amount=item.price_per_day,
                currency="EUR",
            ),
            is_available=item.is_available,
            description=getattr(item, "description", None),
        )
        for item in items
    ]


@router.get(
    "/{bicycle_id}",
    response_model=BicycleV2Public,
    summary="Get bicycle (API v2)",
    description=(
        "Returns detailed bicycle information using the version 2 "
        "response format, including price amount and currency."
    ),
    responses={
        404: {
            "model": Problem,
            "description": "Bicycle not found",
        },
    },
)
async def get_bicycle_v2(
    bicycle_id: Annotated[
        int,
        Path(ge=1, le=9223372036854775807),
    ],
    service: Service,
):
    item = await service.get_bicycle(bicycle_id)

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Bicycle not found",
        )

    return BicycleV2Public(
        id=item.id,
        brand=item.brand,
        model=item.model,
        year=item.year,
        price=PriceV2(
            amount=item.price_per_day,
            currency="EUR",
        ),
        is_available=item.is_available,
        description=getattr(item, "description", None),
    )
