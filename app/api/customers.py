
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.deps import CustomerRepository, Pagination
from app.schemas.customer import CustomerCreate, CustomerPublic
from app.services.customer import CustomerService


router = APIRouter(prefix="/customers", tags=["Customers"])


def get_service(repo: CustomerRepository) -> CustomerService:
    return CustomerService(repo)


Service = Annotated[CustomerService, Depends(get_service)]


@router.get("/", response_model=list[CustomerPublic])
async def list_customers(
    service: Service,
    page: Pagination,
) -> list[CustomerPublic]:
    return service.list_customers(page["limit"], page["offset"])


@router.get(
    "/{customer_id}",
    response_model=CustomerPublic,
    responses={404: {"description": "Клієнта не знайдено"}},
)
async def get_customer(
    customer_id: int,
    service: Service,
) -> CustomerPublic:
    item = service.get_customer(customer_id)
    if item is None:
        raise HTTPException(404, "Клієнта не знайдено")
    return item


@router.post(
    "/",
    response_model=CustomerPublic,
    status_code=201,
)
async def create_customer(
    data: CustomerCreate,
    service: Service,
    response: Response,
) -> CustomerPublic:
    item = service.create_customer(data.model_dump())
    response.headers["Location"] = f"/api/v1/customers/{item['id']}"
    return item


@router.delete(
    "/{customer_id}",
    status_code=204,
    responses={
        404: {"description": "Клієнта не знайдено"},
        409: {"description": "Клієнт має пов'язані оренди"},
    },
)
async def delete_customer(customer_id: int, service: Service) -> None:
    try:
        deleted = service.delete_customer(customer_id)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    if not deleted:
        raise HTTPException(status_code=404, detail="Клієнта не знайдено")

    return None
