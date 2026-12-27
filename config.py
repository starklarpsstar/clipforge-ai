import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "ClipForge AI API"
    database_url: str = "sqlite:///./clipforge.db"
    youtube_api_key: str = ""
    twitch_client_id: str = ""
    twitch_client_secret: str = ""
    cors_origins: str = "http://localhost:5500,http://127.0.0.1:5500"
    max_export_height: int = 1080
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
