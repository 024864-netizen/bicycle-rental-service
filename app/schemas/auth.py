
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{
                "email": "john@example.com",
                "password": "securePassword123",
            }]
        }
    )

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str
    is_active: bool


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{
                "refresh_token": "your-refresh-token"
            }]
        }
    )

    refresh_token: str


class MessageResponse(BaseModel):
    message: str
