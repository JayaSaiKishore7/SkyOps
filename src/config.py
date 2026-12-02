from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SkyOps AI"
    app_env: str = "development"
    debug: bool = False

    database_url: str
    qdrant_url: str = "http://localhost:6333"

    openai_api_key: str = ""
    openai_model: str = ""

    langsmith_tracing: bool = False
    langsmith_api_key: str = ""
    langsmith_project: str = "skyops-ai"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()