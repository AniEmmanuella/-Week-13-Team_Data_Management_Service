"""Application settings loaded from environment variables."""
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Team Data Management Service")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./team_data.db")
    api_token: str = os.getenv("API_TOKEN", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
