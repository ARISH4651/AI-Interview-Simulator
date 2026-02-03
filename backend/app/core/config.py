from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration settings"""
    
    # API Keys
    GEMINI_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    
    # SQLite Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./ai_interview.db"
    
    # JWT Authentication
    SECRET_KEY: str = "your-secret-key-change-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # ChromaDB (Local Vector Store)
    CHROMA_DB_PATH: str = "./chroma_db"
    
    # Local File Storage
    LOCAL_STORAGE_PATH: str = "./storage"
    LOCAL_RESUME_PREFIX: str = "resumes"
    LOCAL_AUDIO_PREFIX: str = "audio"
    
    # App Settings
    APP_NAME: str = "AI Interview Simulator"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_PORT: int = 8000
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://localhost:5000"
    
    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins from comma-separated string"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    # Rate Limits
    GEMINI_RPM_LIMIT: int = 15
    GROQ_RPM_LIMIT: int = 30
    MAX_REQUESTS_PER_USER_PER_DAY: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()

# Create a global settings instance
settings = get_settings()
