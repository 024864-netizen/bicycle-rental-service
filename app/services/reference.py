
from typing import Protocol

import httpx


class ReferenceClient(Protocol):
    async def validate(self, code: str) -> bool:
        ...


class HttpReferenceClient:
    async def validate(self, code: str) -> bool:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                f"https://reference.example.com/codes/{code}"
            )
            response.raise_for_status()
            data = response.json()
            return bool(data.get("valid", False))


def get_reference_client() -> ReferenceClient:
    return HttpReferenceClient()
