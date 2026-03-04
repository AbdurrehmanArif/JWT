from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # JWT Settings
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # File paths
    DATA_FILE: str = "users.json"
    ANALYSIS_FILE: str = "analysis.json"
    
    class Config:
        env_file = ".env"

settings = Settings()