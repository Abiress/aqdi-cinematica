"""Configuration management for AQDI CINEMATICA.

Loads settings from environment variables or .env without ever embedding secrets in source code.
"""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class CinematicaSettings(BaseSettings):
    """Application settings with safe local-first defaults."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    cinematica_env: str = "development"
    cinematica_data_dir: Path = Path("./.cinematica_runtime")
    cinematica_database_url: str = "sqlite:///./.cinematica_runtime/cinematica.db"
    cinematica_default_currency: str = "INR"
    cinematica_api_host: str = "127.0.0.1"
    cinematica_api_port: int = 8000
    cinematica_api_auth_token: str = ""
    cinematica_sandbox_enabled: bool = True
    cinematica_allow_external_uploads: bool = False

    # Local provider endpoints
    ollama_base_url: str = "http://127.0.0.1:11434"
    llamacpp_base_url: str = "http://127.0.0.1:8080"
    vllm_base_url: str = "http://127.0.0.1:8001"
    comfyui_base_url: str = "http://127.0.0.1:8188"

    # Online provider keys (must come from environment, never hardcoded)
    openai_api_key: str = ""
    gemini_api_key: str = ""
    anthropic_api_key: str = ""
    openrouter_api_key: str = ""


@lru_cache(maxsize=1)
def get_settings() -> CinematicaSettings:
    """Return cached application settings and ensure runtime directory exists."""
    settings = CinematicaSettings()
    settings.cinematica_data_dir.mkdir(parents=True, exist_ok=True)
    return settings
