from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    MONGODB_URI: str
    DATABASE_NAME: str = "funds_db"

    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60


@lru_cache()
def get_settings() -> Settings:
    return Settings()
