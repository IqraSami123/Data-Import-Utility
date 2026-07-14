from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Data Import Utility"
    database_url: str = "sqlite+aiosqlite:///./data_import.db"
    log_level: str = "INFO"
    max_upload_size_mb: int = 10
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

settings = Settings()
Path("logs").mkdir(exist_ok=True)
