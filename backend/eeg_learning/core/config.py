from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings and configuration"""

    app_name: str = "Cognify EEG Learning System"
    environment: str = "development"
    debug: bool = True

    database_url: str = "postgresql+asyncpg://cognify:cognify@localhost:5432/cognify"
    redis_url: str = "redis://localhost:6379/0"

    secret_key: str = "change-me-in-production-super-secret-key-12345"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080",
    ]

    max_eeg_readings_cache: int = 1000
    eeg_sampling_rate: float = 250.0

    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
