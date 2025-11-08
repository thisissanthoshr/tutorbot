"""
Configuration settings for TutorBot application
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from pathlib import Path

class Settings(BaseSettings):
    """Application settings"""
    
    # Basic settings
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "your-super-secret-key-change-this-in-production"
    
    # OpenAI Configuration
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_MAX_TOKENS: int = 1000
    
    # Database
    DATABASE_URL: str
    TEST_DATABASE_URL: Optional[str] = None
    
    # Redis (Optional)
    REDIS_URL: Optional[str] = None
    
    # JWT Authentication
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 1
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 10
    RATE_LIMIT_BURST: int = 20
    
    # External APIs
    WIKIPEDIA_API_URL: str = "https://en.wikipedia.org/api/rest_v1"
    KHAN_ACADEMY_API_KEY: Optional[str] = None
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    GOOGLE_CLOUD_TTS_KEY: Optional[str] = None
    
    # Voice Configuration
    ENABLE_VOICE_MODE: bool = True
    TTS_PROVIDER: str = "google"  # google, openai, or local
    
    # Security
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1"]
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/tutorbot.log"
    
    # Feature Flags
    ENABLE_QUIZ_CACHING: bool = True
    ENABLE_CONTENT_MODERATION: bool = True
    ENABLE_ANALYTICS: bool = False
    
    # SMTP Configuration
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    
    # Monitoring
    SENTRY_DSN: Optional[str] = None
    PROMETHEUS_PORT: int = 8001
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

# Create global settings instance
settings = Settings()

# Create logs directory if it doesn't exist
logs_dir = Path("logs")
logs_dir.mkdir(exist_ok=True)
