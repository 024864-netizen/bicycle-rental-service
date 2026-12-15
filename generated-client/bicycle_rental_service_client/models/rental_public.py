from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar, cast

from attrs import define as _attrs_define

from ..types import UNSET, Unset

T = TypeVar("T", bound="RentalPublic")


@_attrs_define
class RentalPublic:
    """
    Attributes:
        bicycle_id (int):
        customer_id (int):
        id (int):
        start_date (datetime.datetime):
        end_date (datetime.datetime | None | Unset):
    """

    bicycle_id: int
    customer_id: int
    id: int
    start_date: datetime.datetime
    end_date: datetime.datetime | None | Unset = UNSET

    def to_dict(self) -> dict[str, Any]:
        bicycle_id = self.bicycle_id

        customer_id = self.customer_id

        id = self.id

        start_date = self.start_date.isoformat()

        end_date: None | str | Unset
        if isinstance(self.end_date, Unset):
            end_date = UNSET
        elif isinstance(self.end_date, datetime.datetime):
            end_date = self.end_date.isoformat()
        else:
            end_date = self.end_date

        field_dict: dict[str, Any] = {}

        field_dict.update(
            {
                "bicycle_id": bicycle_id,
                "customer_id": customer_id,
                "id": id,
                "start_date": start_date,
            }
        )
        if end_date is not UNSET:
            field_dict["end_date"] = end_date

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        bicycle_id = d.pop("bicycle_id")

        customer_id = d.pop("customer_id")

        id = d.pop("id")

        start_date = datetime.datetime.fromisoformat(d.pop("start_date"))

        def _parse_end_date(data: object) -> datetime.datetime | None | Unset:
            if data is None:
                return data
            if isinstance(data, Unset):
                return data
            try:
                if not isinstance(data, str):
                    raise TypeError()
                end_date_type_0 = datetime.datetime.fromisoformat(data)

                return end_date_type_0
            except (TypeError, ValueError, AttributeError, KeyError):
                pass
            return cast(datetime.datetime | None | Unset, data)

        end_date = _parse_end_date(d.pop("end_date", UNSET))

        rental_public = cls(
            bicycle_id=bicycle_id,
            customer_id=customer_id,
            id=id,
            start_date=start_date,
            end_date=end_date,
        )

        return rental_public
