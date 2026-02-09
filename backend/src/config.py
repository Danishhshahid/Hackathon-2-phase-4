"""Configuration module for the MCP Server and Task Tools."""
import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Config(BaseSettings):
    """Application configuration settings loaded from environment variables."""

    # Database settings
    DATABASE_URL: str = Field(default="", env="DATABASE_URL")

    # Environment settings
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=False, env="DEBUG")

    # JWT Authentication settings
    JWT_SECRET_KEY: str = Field(default="", env="JWT_SECRET_KEY")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    # CORS settings
    CORS_ORIGINS_STR: str = Field(default="http://localhost:3000,http://127.0.0.1:3000", env="CORS_ORIGINS")

    # API settings
    API_BASE_URL: str = Field(default="http://localhost:8000", env="API_BASE_URL")
    CHAT_TIMEOUT_MS: int = Field(default=30000, env="CHAT_TIMEOUT_MS")  # 30 seconds

    # OpenAI/MCP Settings
    OPENAI_API_KEY: str = Field(default="", env="OPENAI_API_KEY")
    MCP_SERVER_HOST: str = Field(default="0.0.0.0", env="MCP_SERVER_HOST")
    MCP_SERVER_PORT: int = Field(default=8000, env="MCP_SERVER_PORT")

    # Server settings
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")

    # Database connection settings
    MAX_CONNECTIONS: int = Field(default=10, env="MAX_CONNECTIONS")

    # Additional settings
    LOG_LEVEL: str = Field(default="info", env="LOG_LEVEL")
    OPENROUTER_API_KEY: str = Field(default="", env="OPENROUTER_API_KEY")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True
    )

    @property
    def cors_origins(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.CORS_ORIGINS_STR.split(",") if origin.strip()]

    def validate(self) -> None:
        """Validate that required configuration values are set."""
        if not self.DATABASE_URL:
            raise ValueError("DATABASE_URL environment variable is required")

        if not self.JWT_SECRET_KEY:
            raise ValueError("JWT_SECRET_KEY environment variable is required")

        if len(self.JWT_SECRET_KEY) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters for security")


# Create a config instance
config = Config()