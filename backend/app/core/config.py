from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "EV Charging Management System"
    API_V1_STR: str = "/api/v1"
    
    # Database - Default to SQLite for zero-friction local development, supports PostgreSQL via env variable
    DATABASE_URL: str = "sqlite+aiosqlite:///./ev_charging.db"
    SYNC_DATABASE_URL: Optional[str] = "sqlite:///./ev_charging.db"
    
    # Security
    SECRET_KEY: str = "temporary_super_secret_key_minimum_32_characters_long_12345"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # OCPP Gateway
    OCPP_HOST: str = "0.0.0.0"
    OCPP_PORT: int = 9000
    OCPP_HEARTBEAT_INTERVAL: int = 60
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
