"""All settings in one place. Values come from environment variables or `.env`."""

from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    try_on_provider: Literal["demo", "fashn"] = "demo"
    fashn_api_key: SecretStr = SecretStr("")
    fashn_model: Literal["tryon-v1.6", "tryon-max"] = "tryon-v1.6"

    max_try_ons_per_session: int = Field(default=15, ge=1)
    session_idle_seconds: int = Field(default=300, ge=30)

    catalogue_file: Path = BACKEND_DIR / "data" / "garments.json"
    garment_images_dir: Path = BACKEND_DIR / "data" / "images"
    frontend_dist_dir: Path = BACKEND_DIR.parent / "frontend" / "dist"
