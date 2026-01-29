from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration settings"""
    
    # API Keys
    gemini_api_key: str
    groq_api_key: str
    
    # Firebase
    firebase_project_id: str
    firebase_private_key_path: str = "./firebase-service-account.json"
    
    # ChromaDB
    chroma_db_path: str = "./chroma_db"
    
    # App Settings
    environment: str = "development"
    debug: bool = True
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    
    # Rate Limits
    gemini_rpm_limit: int = 15
    groq_rpm_limit: int = 30
    max_requests_per_user_per_day: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
