from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str
    
    # WHOOP OAuth
    whoop_client_id: str
    whoop_client_secret: str
    whoop_redirect_uri: str
    whoop_webhook_secret: Optional[str] = None
    whoop_api_base_url: str = "https://api.prod.whoop.com"
    
    # App
    secret_key: str
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    
    # CORS
    frontend_url: str = "http://localhost:3000"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
