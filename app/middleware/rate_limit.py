"""
Basic rate limiting middleware (bonus feature).
For production, use a more robust solution like slowapi or redis-based rate limiting.
"""
from fastapi import Request, HTTPException, status
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, Tuple


class RateLimiter:
    """Simple in-memory rate limiter"""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: Dict[str, list] = defaultdict(list)
    
    def is_allowed(self, identifier: str) -> Tuple[bool, int]:
        """
        Check if request is allowed.
        Returns (is_allowed, remaining_requests)
        """
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=self.window_seconds)
        
        # Clean old requests
        self.requests[identifier] = [
            req_time for req_time in self.requests[identifier]
            if req_time > window_start
        ]
        
        # Check limit
        if len(self.requests[identifier]) >= self.max_requests:
            return False, 0
        
        # Add current request
        self.requests[identifier].append(now)
        remaining = self.max_requests - len(self.requests[identifier])
        
        return True, remaining


# Global rate limiter instance
rate_limiter = RateLimiter(max_requests=100, window_seconds=60)


async def check_rate_limit(request: Request):
    """
    Check rate limit for a request.
    Uses user_id from request body or IP address as identifier.
    """
    # For submission endpoints, we can extract user_id from request
    # For other endpoints, use IP address
    identifier = request.client.host
    
    # Try to get user_id from request if available
    if hasattr(request.state, "user_id"):
        identifier = request.state.user_id
    
    is_allowed, remaining = rate_limiter.is_allowed(identifier)
    
    if not is_allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Try again later.",
            headers={"X-RateLimit-Remaining": "0"}
        )
    
    return remaining

