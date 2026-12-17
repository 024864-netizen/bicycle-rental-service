
import httpx

from fastapi import APIRouter, Depends

from app.errors import AppError
from app.services.reference import (
    ReferenceClient,
    get_reference_client,
)

router = APIRouter(
    prefix="/reference-codes",
    tags=["Reference codes"],
)


@router.get("/{code}/validate", include_in_schema=False)
async def validate_reference_code(
    code: str,
    reference_client: ReferenceClient = Depends(get_reference_client),
):
    try:
        valid = await reference_client.validate(code)
    except httpx.ReadTimeout:
        raise AppError(
            status=503,
            code="REFERENCE_SERVICE_TIMEOUT",
            title="Reference service unavailable",
            detail="The reference service did not respond in time.",
            headers={"Retry-After": "30"},
        )

    return {
        "code": code,
        "valid": valid,
    }
