from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.price_v2 import PriceV2


T = TypeVar("T", bound="BicycleV2Public")


@_attrs_define
class BicycleV2Public:
    """
    Attributes:
        brand (str):
        id (int):
        is_available (bool):
        model (str):
        price (PriceV2):
        year (int):
        description (None | str | Unset):
    """

    brand: str
    id: int
    is_available: bool
    model: str
    price: PriceV2
    year: int
    description: None | str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        brand = self.brand

        id = self.id

        is_available = self.is_available

        model = self.model

        price = self.price.to_dict()

        year = self.year

        description: None | str | Unset
        if isinstance(self.description, Unset):
            description = UNSET
        else:
            description = self.description

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "brand": brand,
                "id": id,
                "is_available": is_available,
                "model": model,
                "price": price,
                "year": year,
            }
        )
        if description is not UNSET:
            field_dict["description"] = description

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.price_v2 import PriceV2  # noqa: PLC0415

        d = dict(src_dict)
        brand = d.pop("brand")

        id = d.pop("id")

        is_available = d.pop("is_available")

        model = d.pop("model")

        price = PriceV2.from_dict(d.pop("price"))

        year = d.pop("year")

        def _parse_description(data: object) -> None | str | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            return cast(None | str | Unset, data)

        description = _parse_description(d.pop("description", UNSET))

        bicycle_v2_public = cls(
            brand=brand,
            id=id,
            is_available=is_available,
            model=model,
            price=price,
            year=year,
            description=description,
        )

        bicycle_v2_public.additional_properties = d
        return bicycle_v2_public

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
