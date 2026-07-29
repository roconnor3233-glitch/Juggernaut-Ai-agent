"""
Application configuration settings.
Loads environment variables and provides typed configuration objects.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator, Field
from typing import List, Optional
import json


class Settings(BaseSettings):
    """Main application settings."""
    
    # Application
    app_name: str = "Juggernaut AI Agent"
    app_version: str = "1.0.0"
    app_env: str = "development"
    debug: bool = False  # NEVER True in production — set DEBUG=true in .env for local dev only
    api_version: str = "v1"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Database
    database_url: str
    database_pool_size: int = 10
    database_max_overflow: int = 20
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_cache_ttl: int = 3600
    
    # AI Models
    anthropic_api_key: Optional[str] = None  # Legacy — app uses OpenAI; kept for config compat
    openai_api_key: Optional[str] = None
    use_openai: bool = True
    default_model: str = "gpt-4o"
    model_temperature: float = 0.7
    max_tokens: int = 4096
    
    # Vector Database
    chroma_persist_directory: str = "./data/chroma"
    chroma_collection_name: str = "juggernaut_knowledge"
    
    # Data Sources
    espn_api_key: Optional[str] = None
    sports_reference_api_key: Optional[str] = None
    crunchbase_api_key: Optional[str] = None
    pitchbook_api_key: Optional[str] = None
    
    # Social Media
    twitter_api_key: Optional[str] = None
    twitter_api_secret: Optional[str] = None
    twitter_bearer_token: Optional[str] = None
    
    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    email_from: str = "noreply@juggernautcapital.com"
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    @field_validator('secret_key')
    @classmethod
    def secret_key_must_be_strong(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError('secret_key must be at least 32 characters long')
        return v
    
    # CORS
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    @field_validator('cors_origins', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                # If it's a comma-separated string, split it
                return [origin.strip() for origin in v.split(',')]
        return v
    
    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
    
    # Monitoring
    sentry_dsn: Optional[str] = None
    log_level: str = "INFO"
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    rate_limit_per_hour: int = 1000
    
    # Feature Flags
    enable_outreach_agent: bool = True
    enable_rag_system: bool = True
    enable_authentication: bool = True
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the singleton Settings instance (parsed once, cached for the process lifetime)."""
    return Settings()

# Made with Bob
