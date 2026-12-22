
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    APP_NAME: str = "Recruitment Matching Agent"
    APP_VERSION: str = "0.1.0"

    GOOGLE_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    RESUME_DIRECTORY: Path = PROJECT_ROOT / "data" / "resumes"
    REPORT_DIRECTORY: Path = PROJECT_ROOT / "reports"

    INITIAL_SHORTLIST_SIZE: int = 10
    MAX_CANDIDATE_RESULTS: int = 100

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
