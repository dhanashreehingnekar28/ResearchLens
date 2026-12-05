from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    GEMINI_API_KEY: str = ""
    TAVILY_API_KEY: str = ""
    DATABASE_URL: str = f"sqlite:///{(ROOT_DIR / 'research_brief.db').as_posix()}"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    FRONTEND_URL: str = "http://localhost:5173"
    BACKEND_URL: str = "http://localhost:8001"
    ADMIN_EMAIL: str = "admin@researchbrief.local"
    ADMIN_PASSWORD: str = "Admin@12345"
    ADMIN_NAME: str = "Platform Administrator"


settings = Settings()
