
from pydantic import BaseModel, ConfigDict, Field, field_validator


class CustomerBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        max_length=120
    )
    phone: str = Field(pattern=r"^\+?[0-9]{10,15}$")

    @field_validator("full_name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return value.strip()


class CustomerCreate(CustomerBase):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{
                "full_name": "John Smith",
                "email": "john@example.com",
                "phone": "+48123456789",
            }]
        },
    )


class CustomerUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [{
                "full_name": "John Smith",
                "phone": "+48123456789",
            }]
        },
    )

    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    email: str | None = Field(
        default=None,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        max_length=120
    )
    phone: str | None = Field(
        default=None,
        pattern=r"^\+?[0-9]{10,15}$"
    )


class CustomerPublic(CustomerBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
