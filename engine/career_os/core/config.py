"""Typed application settings loaded from environment / .env."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    career_os_env: Literal["development", "test", "production"] = "development"
    career_os_log_level: str = "INFO"
    career_os_database_url: str = "sqlite:///database/career_os.db"
    career_os_profile_dir: Path = Path("profile")
    career_os_generated_dir: Path = Path("generated")
    career_os_llm_provider: Literal["openai", "anthropic", "google", "ollama", "none"] = "none"

    openai_api_key: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"

    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-4-20250514"

    google_api_key: str | None = None
    google_model: str = "gemini-2.0-flash"

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"

    github_token: str | None = None
    linkedin_email: str | None = None
    linkedin_password: str | None = None

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    notify_email_to: str | None = None

    project_root: Path = Field(default_factory=lambda: Path.cwd())


@lru_cache
def get_settings() -> Settings:
    return Settings()
