"""Rate limiting functionality."""

import time
from collections import defaultdict
from typing import Dict, Tuple
from config import get_settings

settings = get_settings()


class RateLimiter:
    """Simple in-memory rate limiter using sliding window."""
    
    def __init__(self, requests: int = None, window: int = None):
        """
        Initialize rate limiter.
        
        Args:
            requests: Number of requests allowed per window
            window: Time window in seconds
        """
        self.requests = requests or settings.RATE_LIMIT_REQUESTS
        self.window = window or settings.RATE_LIMIT_WINDOW
        self.clients: Dict[str, list] = defaultdict(list)
    
    def is_allowed(self, client_id: str) -> Tuple[bool, Dict]:
        """
        Check if client is allowed to make a request.
        
        Args:
            client_id: Unique client identifier (usually IP address)
            
        Returns:
            Tuple of (allowed: bool, info: dict with remaining requests)
        """
        if not settings.RATE_LIMIT_ENABLED:
            return True, {"remaining": self.requests, "reset_in": 0}
        
        current_time = time.time()
        window_start = current_time - self.window
        
        # Remove old requests outside the window
        self.clients[client_id] = [
            timestamp for timestamp in self.clients[client_id]
            if timestamp > window_start
        ]
        
        remaining = self.requests - len(self.clients[client_id])
        
        if remaining > 0:
            self.clients[client_id].append(current_time)
            return True, {
                "remaining": remaining - 1,
                "reset_in": self.window
            }
        else:
            reset_in = (self.clients[client_id][0] + self.window - current_time) if self.clients[client_id] else 0
            return False, {
                "remaining": 0,
                "reset_in": max(0, int(reset_in))
            }
    
    def reset_client(self, client_id: str) -> None:
        """
        Reset rate limiter for a specific client.
        
        Args:
            client_id: Client identifier to reset
        """
        if client_id in self.clients:
            del self.clients[client_id]
    
    def cleanup_old_clients(self) -> None:
        """Remove old client data to free memory."""
        current_time = time.time()
        window_start = current_time - (self.window * 10)  # Keep data for 10 windows
        
        clients_to_remove = []
        for client_id, timestamps in self.clients.items():
            if not timestamps or max(timestamps) < window_start:
                clients_to_remove.append(client_id)
        
        for client_id in clients_to_remove:
            del self.clients[client_id]


# Global rate limiter instance
limiter = RateLimiter()
