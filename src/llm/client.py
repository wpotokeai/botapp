"""LLM client implementations for Anthropic and OpenAI."""

import logging
from abc import ABC, abstractmethod
from typing import Protocol

from anthropic import AsyncAnthropic
from openai import AsyncOpenAI

from src.config import settings

logger = logging.getLogger(__name__)


class LLMClient(ABC):
    """Abstract base class for LLM clients."""
    
    @abstractmethod
    async def generate_response(
        self,
        messages: list[dict[str, str]],
        system_prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """Generate a response based on message history.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            system_prompt: System prompt for the model
            max_tokens: Maximum tokens in response
            temperature: Temperature for response generation
            
        Returns:
            Generated response text
        """
        pass


class AnthropicClient(LLMClient):
    """Anthropic Claude client implementation."""
    
    def __init__(self, api_key: str, model: str):
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model
    
    async def generate_response(
        self,
        messages: list[dict[str, str]],
        system_prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """Generate response using Claude API."""
        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=messages,
                temperature=temperature
            )
            
            # Extract text from response
            if response.content and len(response.content) > 0:
                return response.content[0].text
            return "Не удалось получить ответ от модели."
            
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise


class OpenAIClient(LLMClient):
    """OpenAI GPT client implementation."""
    
    def __init__(self, api_key: str, model: str):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
    
    async def generate_response(
        self,
        messages: list[dict[str, str]],
        system_prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """Generate response using OpenAI API."""
        try:
            # Prepend system message
            full_messages = [{"role": "system", "content": system_prompt}] + messages
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            if response.choices and len(response.choices) > 0:
                return response.choices[0].message.content or "Не удалось получить ответ."
            return "Не удалось получить ответ от модели."
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise


def get_llm_client() -> LLMClient:
    """Factory function to create appropriate LLM client based on settings.
    
    Returns:
        LLMClient instance based on configured provider
        
    Raises:
        ValueError: If provider is not supported or API key is missing
    """
    provider = settings.llm_provider.lower()
    
    if provider == "anthropic":
        if not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY is required for Anthropic provider")
        return AnthropicClient(
            api_key=settings.anthropic_api_key,
            model=settings.anthropic_model
        )
    
    elif provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required for OpenAI provider")
        return OpenAIClient(
            api_key=settings.openai_api_key,
            model=settings.openai_model
        )
    
    elif provider == "ollama":
        # Ollama uses OpenAI-compatible API
        return OpenAIClient(
            api_key="ollama",  # Ollama doesn't require real API key
            model=settings.openai_model
        )
    
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")
