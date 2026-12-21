
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Smart E-Commerce Agentic AI"
    app_version: str = "1.0.0"
    debug: bool = False

    # MongoDB Atlas connection string
    database_url: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False
    )


settings = Settings()
