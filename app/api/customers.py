
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response

from app.api.deps import CustomerRepository, Pagination
from app.errors import AppError, Problem
from app.schemas.customer import CustomerCreate, CustomerPublic
from app.services.customer import CustomerService


router = APIRouter(prefix="/customers", tags=["Customers"])


def get_service(repo: CustomerRepository) -> CustomerService:
    return CustomerService(repo)


Service = Annotated[CustomerService, Depends(get_service)]


def customer_not_found() -> AppError:
    return AppError(
        status=404,
        code="RESOURCE_NOT_FOUND",
        title="Resource not found",
        detail="Customer not found",
    )


@router.get(
    "/",
    response_model=list[CustomerPublic],
    summary="List customers",
    description=(
        "Returns a paginated list of customers. "
        "The result is controlled by limit and offset parameters."
    ),
)
async def list_customers(
    service: Service,
    page: Pagination,
):
    return await service.list_customers(
        page["limit"],
        page["offset"],
    )


@router.get(
    "/{customer_id}",
    response_model=CustomerPublic,
    summary="Get customer",
    description="Returns customer information by customer ID.",
    responses={
        404: {"model": Problem, "description": "Customer not found"},
    },
)
async def get_customer(
    customer_id: Annotated[int, Path(ge=1, le=2147483647)],
    service: Service,
):
    item = await service.get_customer(customer_id)

    if item is None:
        raise customer_not_found()

    return item


@router.post(
    "/",
    response_model=CustomerPublic,
    status_code=201,
    summary="Create customer",
    description="Creates a new customer record.",
    responses={
        409: {"model": Problem, "description": "Customer already exists"},
    },
)
async def create_customer(
    data: CustomerCreate,
    service: Service,
    response: Response,
):
    try:
        item = await service.create_customer(data.model_dump())
    except ValueError as exc:
        raise AppError(
            status=409,
            code="RESOURCE_CONFLICT",
            title="Resource conflict",
            detail=str(exc),
        ) from exc

    response.headers["Location"] = f"/api/v1/customers/{item.id}"
    return item


@router.delete(
    "/{customer_id}",
    status_code=204,
    summary="Delete customer",
    description=(
        "Deletes a customer by ID. "
        "A customer associated with rentals cannot be deleted."
    ),
    responses={
        404: {"model": Problem, "description": "Customer not found"},
        409: {"model": Problem, "description": "Customer has associated rentals"},
    },
)
async def delete_customer(
    customer_id: Annotated[int, Path(ge=1, le=2147483647)],
    service: Service,
):
    try:
        deleted = await service.delete_customer(customer_id)
    except ValueError as exc:
        raise AppError(
            status=409,
            code="RESOURCE_CONFLICT",
            title="Resource conflict",
            detail=str(exc),
        ) from exc

    if not deleted:
        raise customer_not_found()

    return Response(status_code=204)
