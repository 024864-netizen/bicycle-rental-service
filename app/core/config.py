
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    app_name: str = "Bicycle Rental Service"
    api_key: str
    database_url: str

    jwt_secret: str
    jwt_alg: str = "HS256"
    access_ttl_min: int = 15
    refresh_ttl_days: int = 30
    argon2_memory_cost: int = 65536


settings = Settings()
