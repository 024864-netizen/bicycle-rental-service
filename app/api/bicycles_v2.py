from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.deps import BicycleRepository
from app.schemas.bicycle import (
    BicycleQuery,
    BicycleV2Public,
    PriceV2,
)
from app.services.bicycle import BicycleService


router = APIRouter(prefix="/bicycles", tags=["Bicycles v2"])


def get_service(repo: BicycleRepository) -> BicycleService:
    return BicycleService(repo)


Service = Annotated[BicycleService, Depends(get_service)]


@router.get("/", response_model=list[BicycleV2Public])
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
            price=PriceV2(amount=item.price_per_day, currency="EUR"),
            is_available=item.is_available,
            description=getattr(item, "description", None),
        )
        for item in items
    ]


@router.get("/{bicycle_id}", response_model=BicycleV2Public)
async def get_bicycle_v2(
    bicycle_id: int,
    service: Service,
):
    item = await service.get_bicycle(bicycle_id)

    if item is None:
        raise HTTPException(status_code=404, detail="Bicycle not found")

    return BicycleV2Public(
        id=item.id,
        brand=item.brand,
        model=item.model,
        year=item.year,
        price=PriceV2(amount=item.price_per_day, currency="EUR"),
        is_available=item.is_available,
        description=getattr(item, "description", None),
    )
