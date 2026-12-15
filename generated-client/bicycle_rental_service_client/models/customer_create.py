from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define

T = TypeVar("T", bound="CustomerCreate")


@_attrs_define
class CustomerCreate:
    """
    Attributes:
        email (str):
        full_name (str):
        phone (str):
    """

    email: str
    full_name: str
    phone: str

    def to_dict(self) -> dict[str, Any]:
        email = self.email

        full_name = self.full_name

        phone = self.phone

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "email": email,
                "full_name": full_name,
                "phone": phone,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        email = d.pop("email")

        full_name = d.pop("full_name")

        phone = d.pop("phone")

        customer_create = cls(
            email=email,
            full_name=full_name,
            phone=phone,
        )

        return customer_create
