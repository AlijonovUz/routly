import math
import threading
import time
from collections import deque
from typing import Any, Deque, Dict, List, Optional, Tuple

from routly.conf import settings
from routly.exceptions import TooManyRequests
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware
from routly.stores import BaseRateLimitStore, StoreResolver
from routly.utils import get_client_ip, matches_path_pattern


class SlidingWindowLimiter(BaseRateLimitStore):
    """Thread-safe in-memory sliding-window request rate limiter."""

    def __init__(self) -> None:
        """Initializes request timestamp buckets and synchronization lock."""
        self._requests: Dict[str, Deque[float]] = {}
        self._lock: threading.Lock = threading.Lock()

    def reset(self) -> None:
        """Clears all tracked client request timestamps."""
        with self._lock:
            self._requests.clear()

    def check(
        self, key: str, max_requests: int, window: int
    ) -> Tuple[int, Optional[int]]:
        """Records a request hit for key and returns (remaining, retry_after_seconds)."""
        now = time.monotonic()
        cutoff = now - window

        with self._lock:
            history = self._requests.setdefault(key, deque())
            while history and history[0] <= cutoff:
                history.popleft()

            if len(history) >= max_requests:
                retry_after = max(1, math.ceil(history[0] + window - now))
                return 0, retry_after

            history.append(now)
            remaining = max(0, max_requests - len(history))
            return remaining, None


class RateLimitMiddleware(BaseMiddleware):
    """Applies a thread-safe sliding-window rate limit globally or per endpoint."""

    def __init__(self, store: Optional[BaseRateLimitStore] = None) -> None:
        """Initializes the middleware with an optional rate-limit store backend."""
        self._default_store: SlidingWindowLimiter = SlidingWindowLimiter()
        self._store_resolver: StoreResolver = StoreResolver(
            "RATE_LIMIT_STORE", explicit_store=store
        )

    @property
    def store(self) -> BaseRateLimitStore:
        """Returns the active rate-limit store from override, settings, or memory."""
        return self._store_resolver.get(self._default_store)

    @property
    def _limiter(self) -> BaseRateLimitStore:
        """Backward-compatible alias exposing the active rate-limit store."""
        return self.store

    @property
    def enabled(self) -> bool:
        """Whether rate limiting enforcement is active."""
        return getattr(settings, "RATE_LIMIT_ENABLED", True)

    @property
    def max_requests(self) -> int:
        """Maximum number of requests permitted per client within the time window."""
        return getattr(settings, "RATE_LIMIT_REQUESTS", 100)

    @property
    def window(self) -> int:
        """Sliding time window duration in seconds."""
        return getattr(settings, "RATE_LIMIT_WINDOW", 60)

    @property
    def scope_mode(self) -> str:
        """Bucket key strategy: 'global' (by IP) or 'endpoint' (by IP and URL path)."""
        return getattr(settings, "RATE_LIMIT_SCOPE", "global")

    @property
    def exempt_paths(self) -> List[str]:
        """URL paths or wildcard prefixes excluded from global rate limiting."""
        return getattr(settings, "RATE_LIMIT_EXEMPT_PATHS", [])

    def _is_exempt(self, path: str) -> bool:
        """Returns True if the given request path matches an exempt pattern."""
        return matches_path_pattern(path, self.exempt_paths)

    def reset(self) -> None:
        """Clears all recorded client request timestamps."""
        self.store.reset()

    def process_request(self, request: Request) -> Optional[Any]:
        """Checks client request frequency and raises TooManyRequests when limit is exceeded."""
        if not self.enabled or self.max_requests <= 0 or self.window <= 0:
            return None

        if self._is_exempt(request.path):
            request._rate_limit_exempt = True
            return None

        client_ip = get_client_ip(request)
        key = (
            f"{client_ip}:{request.path}"
            if self.scope_mode == "endpoint"
            else client_ip
        )
        remaining, retry_after = self.store.check(key, self.max_requests, self.window)

        if retry_after is not None:
            raise TooManyRequests(
                f"Rate limit exceeded. Try again in {retry_after}s.",
                headers={
                    "X-RateLimit-Limit": str(self.max_requests),
                    "X-RateLimit-Remaining": "0",
                    "Retry-After": str(retry_after),
                },
            )

        request._rate_limit_remaining = remaining
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        """Attaches rate limit headers unless exempt or already set by @rate_limit."""
        if (
            not self.enabled
            or self.max_requests <= 0
            or self.window <= 0
            or getattr(request, "_rate_limit_exempt", False)
        ):
            return response

        if "X-RateLimit-Limit" not in response.headers:
            response.headers["X-RateLimit-Limit"] = str(self.max_requests)
            if hasattr(request, "_rate_limit_remaining"):
                response.headers["X-RateLimit-Remaining"] = str(
                    request._rate_limit_remaining
                )

        return response
