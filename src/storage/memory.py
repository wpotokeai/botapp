"""Memory storage for dialogue history."""

import logging
from abc import ABC, abstractmethod
from collections import defaultdict
from typing import Dict, List

from src.config import settings

logger = logging.getLogger(__name__)


class MemoryStorage(ABC):
    """Abstract base class for memory storage."""
    
    @abstractmethod
    async def get_history(self, user_id: int) -> List[Dict[str, str]]:
        """Get dialogue history for a user.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            List of message dicts with 'role' and 'content' keys
        """
        pass
    
    @abstractmethod
    async def add_message(self, user_id: int, role: str, content: str) -> None:
        """Add a message to user's history.
        
        Args:
            user_id: Telegram user ID
            role: Message role ('user' or 'assistant')
            content: Message content
        """
        pass
    
    @abstractmethod
    async def clear_history(self, user_id: int) -> None:
        """Clear dialogue history for a user.
        
        Args:
            user_id: Telegram user ID
        """
        pass


class InMemoryStorage(MemoryStorage):
    """In-memory storage implementation using dict."""
    
    def __init__(self, max_history_length: int | None = None):
        """Initialize in-memory storage.
        
        Args:
            max_history_length: Maximum number of messages to keep per user
        """
        self._storage: Dict[int, List[Dict[str, str]]] = defaultdict(list)
        self._max_length = max_history_length or settings.max_history_length
    
    async def get_history(self, user_id: int) -> List[Dict[str, str]]:
        """Get dialogue history for a user."""
        return self._storage[user_id].copy()
    
    async def add_message(self, user_id: int, role: str, content: str) -> None:
        """Add a message to user's history."""
        message = {"role": role, "content": content}
        self._storage[user_id].append(message)
        
        # Trim history if exceeds max length
        if len(self._storage[user_id]) > self._max_length * 2:  # *2 for user+assistant pairs
            excess = len(self._storage[user_id]) - self._max_length * 2
            self._storage[user_id] = self._storage[user_id][excess:]
            logger.debug(f"Trimmed history for user {user_id}, removed {excess} messages")
    
    async def clear_history(self, user_id: int) -> None:
        """Clear dialogue history for a user."""
        self._storage[user_id] = []
        logger.info(f"Cleared history for user {user_id}")
