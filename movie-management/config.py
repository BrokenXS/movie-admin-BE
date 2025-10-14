from pydantic import BaseSettings, Field
from functools import lru_cache

class Settings(BaseSettings):
    app_env: str = Field("development", env="APP_ENV")
    postgres_user: str = Field(..., env="POSTGRES_USER")
    postgres_password: str = Field(..., env="POSTGRES_PASSWORD")
    postgres_db: str = Field(..., env="POSTGRES_DB")
    postgres_host: str = Field("localhost", env="POSTGRES_HOST")
    postgres_port: int = Field(5432, env="POSTGRES_PORT")
    database_url: str = Field("", env="DATABASE_URL")
    uvicorn_port: int = Field(8000, env="UVICORN_PORT")
    log_level: str = Field("info", env="LOG_LEVEL")

    class Config:
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()