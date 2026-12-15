from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="BicyclePublic")


@_attrs_define
class BicyclePublic:
    """
    Attributes:
        brand (str):
        id (int):
        model (str):
        price_per_day (float):
        year (int):
        description (None | str | Unset):
        is_available (bool | Unset):  Default: True.
    """

    brand: str
    id: int
    model: str
    price_per_day: float
    year: int
    description: None | str | Unset = UNSET
    is_available: bool | Unset = True

    def to_dict(self) -> dict[str, Any]:
        brand = self.brand

        id = self.id

        model = self.model

        price_per_day = self.price_per_day

        year = self.year

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        is_available = self.is_available

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "brand": brand,
                "id": id,
                "model": model,
                "price_per_day": price_per_day,
                "year": year,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description
        if is_available is not UNSET:
            field_dict["is_available"] = is_available

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        brand = d.pop("brand")

        id = d.pop("id")

        model = d.pop("model")

        price_per_day = d.pop("price_per_day")

        year = d.pop("year")

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        is_available = d.pop("is_available", UNSET)

        bicycle_public = cls(
            brand=brand,
            id=id,
            model=model,
            price_per_day=price_per_day,
            year=year,
            description=description,
            is_available=is_available,
        )

        return bicycle_public
