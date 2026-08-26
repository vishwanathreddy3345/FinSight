from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import secrets


class Settings(BaseSettings):
    APP_NAME: str = "FINsight"
    APP_ENV: str = "development"
    DATABASE_URL: str = "sqlite:///./finsight.db"
    # In development, a random secret is generated per process when JWT_SECRET
    # is not provided. Production requires JWT_SECRET to be explicitly set.
    JWT_SECRET: str = ""
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]

    model_config = SettingsConfigDict(env_file=".env", extra="allow")


settings = Settings()

if settings.APP_ENV.lower() in {"production", "prod"}:
    if not settings.JWT_SECRET or len(settings.JWT_SECRET) < 32:
        raise RuntimeError("JWT_SECRET must be explicitly set to a strong secret (32+ characters) in production.")
elif not settings.JWT_SECRET:
    settings.JWT_SECRET = secrets.token_urlsafe(32)
