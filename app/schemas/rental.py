
from datetime import datetime, timezone

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class RentalBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bicycle_id: int = Field(gt=0)
    customer_id: int = Field(gt=0)
    start_date: datetime
    end_date: datetime | None = None

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date is not None:
            start = self.start_date
            end = self.end_date

            if start.tzinfo is None:
                start = start.replace(tzinfo=timezone.utc)
            else:
                start = start.astimezone(timezone.utc)

            if end.tzinfo is None:
                end = end.replace(tzinfo=timezone.utc)
            else:
                end = end.astimezone(timezone.utc)

            if end <= start:
                raise ValueError(
                    "Дата завершения должна быть позже даты начала"
                )

        return self


class RentalCreate(RentalBase):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{
                "bicycle_id": 1,
                "customer_id": 1,
                "start_date": "2026-12-20T10:00:00",
                "end_date": "2026-12-22T10:00:00",
            }]
        },
    )


class RentalUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{
                "end_date": "2026-12-22T10:00:00"
            }]
        },
    )

    end_date: datetime | None = None


class RentalPublic(RentalBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
