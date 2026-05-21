from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "openai/gpt-4o-mini"
    app_host: str = "0.0.0.0"
    app_port: int = 8080
    app_title: str = "Генератор отмазок"
    request_timeout_sec: float = 30.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
