"""Application configuration."""
from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    database_url: str = Field(default="postgresql+asyncpg://safestay:replace-with-a-local-password@localhost:5432/safestay", validation_alias=AliasChoices("DATABASE_URL", "database_url"))

    @field_validator("database_url")
    @classmethod
    def use_asyncpg_driver(cls, value: str) -> str:
        for prefix in ("postgres://", "postgresql://"):
            if value.startswith(prefix):
                return "postgresql+asyncpg://" + value[len(prefix):]
        return value
    
    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", validation_alias=AliasChoices("REDIS_URL", "redis_url"))

    # CORS
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:80",
        validation_alias=AliasChoices("CORS_ORIGINS", "cors_origins"),
    )
    
    # JWT
    jwt_secret_key: str = Field(default="safestay-development-secret-change-me", validation_alias=AliasChoices("SECRET_KEY", "JWT_SECRET_KEY", "jwt_secret_key"))
    jwt_algorithm: str = Field(default="HS256", validation_alias=AliasChoices("ALGORITHM", "JWT_ALGORITHM", "jwt_algorithm"))
    access_token_expire_minutes: int = Field(default=30, validation_alias=AliasChoices("ACCESS_TOKEN_EXPIRE_MINUTES", "access_token_expire_minutes"))
    refresh_token_expire_days: int = Field(default=7, validation_alias=AliasChoices("REFRESH_TOKEN_EXPIRE_DAYS", "refresh_token_expire_days"))
    
    # AI Providers
    groq_api_key: str = Field(default="", validation_alias=AliasChoices("GROQ_API_KEY", "groq_api_key"))
    gemini_api_key: str = Field(default="", validation_alias=AliasChoices("GEMINI_API_KEY", "gemini_api_key"))
    ai_provider: Literal["groq", "gemini", "mock"] = Field(default="mock", validation_alias=AliasChoices("AI_PROVIDER", "ai_provider"))
    
    # Application
    environment: Literal["development", "production", "test"] = Field(default="development", validation_alias=AliasChoices("ENVIRONMENT", "environment"))
    log_level: str = "INFO"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Rate Limiting
    rate_limit_requests: int = Field(default=100, validation_alias=AliasChoices("RATE_LIMIT_PER_MINUTE", "rate_limit_requests"))
    rate_limit_window: int = 60
    
    # Agent Configuration
    max_tool_calls_per_run: int = Field(default=8, validation_alias=AliasChoices("MAX_TOOL_CALLS", "max_tool_calls_per_run"))
    max_critic_loops: int = Field(default=3, validation_alias=AliasChoices("MAX_CRITIC_LOOPS", "max_critic_loops"))
    run_timeout_seconds: int = Field(default=120, validation_alias=AliasChoices("AGENT_TIMEOUT_SECONDS", "run_timeout_seconds"))
    token_budget_per_run: int = Field(default=10000, validation_alias=AliasChoices("TOKEN_BUDGET_PER_RUN", "token_budget_per_run"))

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_prefix="",
        extra="ignore",
        case_sensitive=False,
    )


settings = Settings()
