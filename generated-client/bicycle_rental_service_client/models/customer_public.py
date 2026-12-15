from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="CustomerPublic")


@_attrs_define
class CustomerPublic:
    """
    Attributes:
        email (str):
        full_name (str):
        id (int):
        phone (str):
    """

    email: str
    full_name: str
    id: int
    phone: str

    def to_dict(self) -> dict[str, Any]:
        email = self.email

        full_name = self.full_name

        id = self.id

        phone = self.phone

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "email": email,
                "full_name": full_name,
                "id": id,
                "phone": phone,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        email = d.pop("email")

        full_name = d.pop("full_name")

        id = d.pop("id")

        phone = d.pop("phone")

        customer_public = cls(
            email=email,
            full_name=full_name,
            id=id,
            phone=phone,
        )

        return customer_public
