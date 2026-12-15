
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BicycleBase(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{
                "brand": "Trek",
                "model": "Marlin 5",
                "year": 2024,
                "price_per_day": 25.0,
                "is_available": True,
                "description": "Mountain bicycle",
            }]
        },
    )

    brand: str = Field(min_length=2, max_length=50, examples=["Trek"])
    model: str = Field(min_length=1, max_length=50, examples=["Marlin 5"])
    year: int = Field(ge=2000, le=2026, examples=[2024])
    price_per_day: float = Field(gt=0, le=10000, examples=[25.0])
    is_available: bool = True
    description: str | None = None

    @field_validator("brand", "model")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        return value.strip()


class BicycleCreate(BicycleBase):
    pass


class BicycleUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{
                "price_per_day": 30.0,
                "is_available": True,
            }]
        },
    )

    brand: str | None = Field(default=None, min_length=2, max_length=50)
    model: str | None = Field(default=None, min_length=1, max_length=50)
    year: int | None = Field(default=None, ge=2000, le=2026)
    price_per_day: float | None = Field(default=None, gt=0, le=10000)
    is_available: bool | None = None
    description: str | None = None

    @field_validator("brand", "model")
    @classmethod
    def normalize_text(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None


class BicyclePublic(BicycleBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class BicycleQuery(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{
                "brand": "Trek",
                "year": 2024,
                "is_available": True,
                "sort": "brand",
                "limit": 20,
                "offset": 0,
            }]
        },
    )

    brand: str | None = Field(default=None, min_length=2, max_length=50)
    year: int | None = Field(default=None, ge=2000, le=2026)
    is_available: bool | None = None

    sort: Literal[
        "brand", "-brand", "year", "-year",
        "price_per_day", "-price_per_day",
    ] = "brand"

    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0, le=2147483647)


class BicyclePage(BaseModel):
    items: list[BicyclePublic]
    total: int
    limit: int
    offset: int


# V2 schemas: price is represented as amount + currency.

class PriceV2(BaseModel):
    amount: float = Field(gt=0, le=10000)
    currency: Literal["EUR"] = "EUR"


class BicycleV2Public(BaseModel):
    id: int
    brand: str
    model: str
    year: int
    price: PriceV2
    is_available: bool
    description: str | None = None
