from functools import lru_cache
import os
from dotenv import load_dotenv
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()

class Settings(BaseSettings):
    APP_NAME: str = "PulseGrid"
    ENVIRONMENT: Literal["development", "staging", "production"] = "production"
    DEBUG: bool = True


    DATABASE_URL: str = os.getenv("DATABASE_CONNECTION_STRING") or " "
    CORE_API_TASK_REDIS_TCP_URL: str = (
        os.getenv("CORE_API_REDIS_TCP_URL")
        or os.getenv("CORE_API_TASK_REDIS_TCP_URL")
        or ""
    )



    collection_exchange: str = "pulsegrid.collections"
    core_api_queue: str = "core_api.collections.ready"
    core_api_binding_key: str = "collection.ready.#"
    core_api_dlx: str = "core_api.collections.dlx"
    core_api_dlq: str = "core_api.collections.ready.dlq"


    model_config = SettingsConfigDict(
        # Read from a local environment file if variables are not in env
        env_file=".env",
        # Ignore extra environment variables passed to the container
        extra="ignore",
        # Case-insensitive environment matching
        case_sensitive=False  # Changed to False for looser, safer cross-platform container deploys
    )

@lru_cache  # this decorator is used to cache the expensive function calls , should be used in the fuctions that retrns sam thing again and again , not the functions that generatees dynamic content.
def get_settings() -> Settings:
    return Settings()

# Instantiate for easy structural access across your app components
settings = get_settings()