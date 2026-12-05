from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Local-only runtime configuration. Secrets and paths come from the environment."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "ZimSovereign AI"
    model_path: Path = Path("./models")
    data_path: Path = Path("./data")
    output_path: Path = Path("./data/output")
    samples_path: Path = Path("./samples")
    allow_external_ai: bool = False

    @property
    def allowed_extensions(self) -> frozenset[str]:
        return frozenset({".pdf", ".docx", ".txt", ".csv"})


@lru_cache
def get_settings() -> Settings:
    return Settings()
