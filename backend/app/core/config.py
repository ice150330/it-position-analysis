"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = "IT岗位招聘数据分析平台"
    app_version: str = "3.1.0"
    debug: bool = False

    # Database (relative to project root)
    database_url: str = "sqlite:///database/jobs.db"
    db_pool_size: int = 5
    db_max_overflow: int = 10

    # Paths
    project_root: Path = Path(__file__).parent.parent.parent
    model_path: Path = Path("models")

    # CORS
    cors_origins: list[str] = ["*"]
    cors_credentials: bool = False

    # Cache
    cache_ttl_seconds: int = 300

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
