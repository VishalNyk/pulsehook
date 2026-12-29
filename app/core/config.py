from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql+asyncpg://pulsehook:pulsehook_dev_pw@127.0.0.1:5432/pulsehook"
    test_database_url: str = (
        "postgresql+asyncpg://pulsehook:pulsehook_dev_pw@127.0.0.1:5432/pulsehook_test"
    )
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
