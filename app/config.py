from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # AI API Keys
    openai_api_key: Optional[str] = None
    stability_api_key: Optional[str] = None
    
    # File Storage
    upload_folder: str = "uploads/"
    max_file_size: int = 5242880  # 5MB
    
    class Config:
        env_file = ".env"

settings = Settings()
