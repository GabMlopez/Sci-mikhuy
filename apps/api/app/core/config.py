from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_url: str = "postgresql+psycopg://scymikhuy:local-dev-only@localhost:5432/scymikhuy"
    mongo_url: str = "mongodb://localhost:27017"
    mongo_db: str = "scymikhuy"
    redis_url: str = "redis://localhost:6379/0"
    cors_origins: str = "http://localhost:3000"
    menu_cache_ttl: int = 300
    session_cache_ttl: int = 86400
    max_image_size_mb: int = 8
    auto_seed: bool = True

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
