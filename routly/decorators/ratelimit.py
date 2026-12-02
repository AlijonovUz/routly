import functools
from typing import Any, Callable, Optional

from routly.conf import settings
from routly.exceptions import TooManyRequests
from routly.http import Request, Response, build_response
from routly.middleware.ratelimit import SlidingWindowLimiter
from routly.stores import BaseRateLimitStore, StoreResolver
from routly.utils import get_client_ip

_decorator_limiter: SlidingWindowLimiter = SlidingWindowLimiter()
_decorator_store_resolver: StoreResolver = StoreResolver("RATE_LIMIT_STORE")


def reset_rate_limits() -> None:
    """Clears all rate-limit buckets tracked by @rate_limit decorators."""
    _decorator_store_resolver.get(_decorator_limiter).reset()


def rate_limit(
    requests: int = 60,
    window: int = 60,
    scope: Optional[str] = None,
    store: Optional[BaseRateLimitStore] = None,
) -> Callable[[Callable[..., Any]], Callable[..., Response]]:
    """Decorator enforcing a per-endpoint or shared-scope sliding-window rate limit."""

    def decorator(handler: Callable[..., Any]) -> Callable[..., Response]:
        scope_name = scope or f"{handler.__module__}.{handler.__qualname__}"

        @functools.wraps(handler)
        def wrapper(request: Request, *args: Any, **kwargs: Any) -> Response:
            if (
                not getattr(settings, "RATE_LIMIT_ENABLED", True)
                or requests <= 0
                or window <= 0
            ):
                return build_response(handler(request, *args, **kwargs))

            active_store: BaseRateLimitStore = (
                store
                if store is not None
                else _decorator_store_resolver.get(_decorator_limiter)
            )
            client_ip = get_client_ip(request)
            key = f"{scope_name}:{client_ip}"
            remaining, retry_after = active_store.check(key, requests, window)

            if retry_after is not None:
                raise TooManyRequests(
                    f"Rate limit exceeded. Try again in {retry_after}s.",
                    headers={
                        "X-RateLimit-Limit": str(requests),
                        "X-RateLimit-Remaining": "0",
                        "Retry-After": str(retry_after),
                    },
                )

            response = build_response(handler(request, *args, **kwargs))
            response.headers["X-RateLimit-Limit"] = str(requests)
            response.headers["X-RateLimit-Remaining"] = str(remaining)
            return response

        return wrapper

    return decorator
