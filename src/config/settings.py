"""Application configuration using Pydantic Settings."""

from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Telegram
    telegram_bot_token: str = Field(..., description="Telegram Bot API Token")
    
    # LLM Provider
    llm_provider: Literal["anthropic", "openai", "ollama"] = Field(
        default="anthropic",
        description="LLM provider to use"
    )
    
    # Anthropic
    anthropic_api_key: str = Field(default="", description="Anthropic API Key")
    anthropic_model: str = Field(
        default="claude-3-5-sonnet-20241022",
        description="Anthropic model name"
    )
    
    # OpenAI
    openai_api_key: str = Field(default="", description="OpenAI API Key")
    openai_model: str = Field(default="gpt-4o", description="OpenAI model name")
    
    # Bot Settings
    max_history_length: int = Field(
        default=10,
        description="Maximum number of messages to keep in history"
    )
    max_tokens: int = Field(
        default=4096,
        description="Maximum tokens in LLM response"
    )
    temperature: float = Field(
        default=0.7,
        description="LLM temperature"
    )
    
    # Admin
    admin_user_ids: str = Field(
        default="",
        description="Comma-separated list of admin user IDs"
    )
    
    # Rate Limiting
    max_requests_per_minute: int = Field(
        default=10,
        description="Maximum requests per minute per user"
    )
    max_requests_per_hour: int = Field(
        default=100,
        description="Maximum requests per hour per user"
    )
    
    @property
    def admin_ids(self) -> list[int]:
        """Parse admin user IDs from comma-separated string."""
        if not self.admin_user_ids:
            return []
        return [int(uid.strip()) for uid in self.admin_user_ids.split(",") if uid.strip()]


# Global settings instance
settings = Settings()
