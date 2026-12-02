from abc import ABC, abstractmethod
import importlib
from typing import Any, Dict, Optional, Tuple

from routly.conf import settings


def resolve_redis_client(
    client: Optional[Any] = None,
    url: Optional[str] = None,
) -> Any:
    """Returns a Redis client instance or builds one lazily from url/REDIS_URL."""
    if client is not None:
        return client

    try:
        import redis
    except ImportError as exc:
        raise ImportError(
            "The 'redis' package is required to use Redis stores. "
            "Install it with: pip install redis"
        ) from exc

    target_url = url or getattr(settings, "REDIS_URL", "redis://localhost:6379/0")
    return redis.from_url(target_url)


def resolve_store(target: Any) -> Any:
    """Resolves a store backend from an instance, class, or dotted import path."""
    if isinstance(target, str):
        module_path, attr_name = target.rsplit(".", 1)
        module = importlib.import_module(module_path)
        loaded = getattr(module, attr_name)
        return loaded() if isinstance(loaded, type) else loaded
    if isinstance(target, type):
        return target()
    return target


class StoreResolver:
    """Resolves and caches a store backend from an explicit instance or setting."""

    def __init__(self, setting_name: str, explicit_store: Optional[Any] = None) -> None:
        """Stores the setting key and optional explicit backend override."""
        self.setting_name: str = setting_name
        self.explicit_store: Optional[Any] = explicit_store
        self._cached_target: Any = None
        self._cached_store: Optional[Any] = None

    def get(self, default_store: Optional[Any] = None) -> Any:
        """Returns the active store instance from override, setting, or default."""
        if self.explicit_store is not None:
            return self.explicit_store

        configured = getattr(settings, self.setting_name, None)
        if configured is None:
            return default_store

        if isinstance(configured, (str, type)):
            if configured != self._cached_target or self._cached_store is None:
                self._cached_target = configured
                self._cached_store = resolve_store(configured)
            return self._cached_store

        return configured


class BaseRateLimitStore(ABC):
    """Abstract store interface for rate-limiting backends."""

    @abstractmethod
    def check(
        self, key: str, max_requests: int, window: int
    ) -> Tuple[int, Optional[int]]:
        """Records a request hit and returns (remaining, retry_after_seconds)."""

    @abstractmethod
    def reset(self) -> None:
        """Clears all recorded rate-limit state."""


class BaseSessionStore(ABC):
    """Abstract server-side store interface for SessionMiddleware."""

    @abstractmethod
    def load(self, session_id: str) -> Dict[str, Any]:
        """Loads a session dictionary by session_id, returning {} if missing."""

    @abstractmethod
    def save(self, session_id: str, data: Dict[str, Any], max_age: int) -> None:
        """Persists a session dictionary with an expiration TTL in seconds."""

    @abstractmethod
    def delete(self, session_id: str) -> None:
        """Deletes a stored session by session_id."""
