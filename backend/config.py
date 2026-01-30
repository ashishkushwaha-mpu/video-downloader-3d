import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from datetime import timedelta

class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Settings
    API_TITLE: str = "3D Video Downloader API"
    API_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Server Settings
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", 8000))
    WORKERS: int = int(os.getenv("WORKERS", 4))
    
    # CORS Settings
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["*"]
    CORS_ALLOW_HEADERS: list = ["*"]
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 10  # requests per window
    RATE_LIMIT_WINDOW: int = 60  # seconds
    
    # File Settings
    TEMP_DIR: str = os.getenv("TEMP_DIR", "./backend/temp")
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", 5 * 1024 * 1024 * 1024))  # 5GB
    ALLOWED_EXTENSIONS: list = ["mp4", "webm", "avi", "mov", "mkv", "flv", "wmv"]
    
    # Cleanup Settings
    CLEANUP_ENABLED: bool = True
    CLEANUP_INTERVAL: int = 300  # seconds (5 minutes)
    FILE_RETENTION_TIME: int = 3600  # seconds (1 hour)
    
    # Download Settings
    DOWNLOAD_TIMEOUT: int = 300  # seconds
    CHUNK_SIZE: int = 1024 * 1024  # 1MB
    MAX_RETRIES: int = 3
    
    # Supported Platforms
    SUPPORTED_PLATFORMS: list = [
        "youtube.com",
        "youtu.be",
        "instagram.com",
        "tiktok.com",
        "facebook.com",
        "twitter.com",
        "x.com",
        "vimeo.com",
        "dailymotion.com",
        "twitch.tv",
        "reddit.com",
        "pinterest.com",
    ]
    
    # Security
    ENABLE_HTTPS: bool = os.getenv("ENABLE_HTTPS", "False").lower() == "true"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
