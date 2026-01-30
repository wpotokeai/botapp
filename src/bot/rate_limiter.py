"""Rate limiting for bot users."""

import time
import logging
from collections import defaultdict
from typing import Dict, List

from src.config import settings

logger = logging.getLogger(__name__)


class RateLimiter:
    """Rate limiter to prevent abuse."""
    
    def __init__(
        self,
        max_per_minute: int | None = None,
        max_per_hour: int | None = None
    ):
        """Initialize rate limiter.
        
        Args:
            max_per_minute: Maximum requests per minute
            max_per_hour: Maximum requests per hour
        """
        self._max_per_minute = max_per_minute or settings.max_requests_per_minute
        self._max_per_hour = max_per_hour or settings.max_requests_per_hour
        self._requests: Dict[int, List[float]] = defaultdict(list)
    
    def _cleanup_old_requests(self, user_id: int, now: float) -> None:
        """Remove requests older than 1 hour."""
        one_hour_ago = now - 3600
        self._requests[user_id] = [
            ts for ts in self._requests[user_id]
            if ts > one_hour_ago
        ]
    
    def is_allowed(self, user_id: int) -> bool:
        """Check if user is allowed to make a request.
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            True if request is allowed, False otherwise
        """
        now = time.time()
        self._cleanup_old_requests(user_id, now)
        
        requests = self._requests[user_id]
        
        # Check per-minute limit
        one_minute_ago = now - 60
        requests_last_minute = sum(1 for ts in requests if ts > one_minute_ago)
        if requests_last_minute >= self._max_per_minute:
            logger.warning(f"User {user_id} hit per-minute rate limit")
            return False
        
        # Check per-hour limit
        if len(requests) >= self._max_per_hour:
            logger.warning(f"User {user_id} hit per-hour rate limit")
            return False
        
        return True
    
    def record_request(self, user_id: int) -> None:
        """Record a request for rate limiting.
        
        Args:
            user_id: Telegram user ID
        """
        self._requests[user_id].append(time.time())
