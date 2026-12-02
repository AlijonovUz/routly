import importlib
import os
import sys
from pathlib import Path
from typing import Any, FrozenSet, List, Optional, Union

VALID_ERROR_FORMATS: FrozenSet[str] = frozenset({"auto", "json", "html"})


class Settings:
    """Manages application-wide configuration settings with environment-based module discovery."""

    def __init__(self) -> None:
        """Initializes default settings and loads user-defined overrides."""
        self.DEBUG: bool = True
        self.SECRET_KEY: str = "routly-secret-key-default"
        self.TEMPLATES: List[dict[str, Any]] = []
        self.MIDDLEWARE: List[str] = []
        self.ALLOWED_HOSTS: List[str] = ["*"]
        self.STATIC_URL: str = "/static/"
        self.STATIC_ROOT: Optional[Union[str, Path]] = None
        self.MEDIA_URL: str = "/media/"
        self.MEDIA_ROOT: Optional[Union[str, Path]] = None

        self.SESSION_COOKIE_NAME: str = "session"
        self.SESSION_COOKIE_MAX_AGE: int = 1209600
        self.SESSION_COOKIE_PATH: str = "/"
        self.SESSION_COOKIE_HTTPONLY: bool = True
        self.SESSION_COOKIE_SAMESITE: str = "Lax"
        self.SESSION_COOKIE_SECURE: bool = False
        self.SESSION_STORE: Optional[Any] = None

        self.CSRF_COOKIE_NAME: str = "csrftoken"
        self.CSRF_COOKIE_PATH: str = "/"
        self.CSRF_COOKIE_HTTPONLY: bool = False
        self.CSRF_COOKIE_SAMESITE: str = "Lax"
        self.CSRF_COOKIE_SECURE: bool = False
        self.CSRF_EXEMPT_PATHS: List[str] = []

        self.LOGGING_ENABLED: bool = True
        self.LOGGING_COLORS: bool = True

        self.RATE_LIMIT_ENABLED: bool = True
        self.RATE_LIMIT_REQUESTS: int = 100
        self.RATE_LIMIT_WINDOW: int = 60
        self.RATE_LIMIT_SCOPE: str = "global"
        self.RATE_LIMIT_EXEMPT_PATHS: List[str] = []
        self.RATE_LIMIT_STORE: Optional[Any] = None

        self.REDIS_URL: str = "redis://localhost:6379/0"

        self.API_KEYS: List[str] = []
        self.API_PREFIXES: List[str] = ["/api/"]
        self.ERROR_FORMAT: str = "auto"

        self._loaded_module: Optional[str] = None
        self._setup()

    def __setattr__(self, name: str, value: Any) -> None:
        """Validates constrained configuration fields when attributes are assigned."""
        if name == "ERROR_FORMAT":
            if not isinstance(value, str):
                raise ValueError(
                    f"Invalid ERROR_FORMAT: {value!r}. Expected 'auto', 'json', or 'html'."
                )
            normalized = value.strip().lower()
            if normalized not in VALID_ERROR_FORMATS:
                raise ValueError(
                    f"Invalid ERROR_FORMAT: {value!r}. Expected 'auto', 'json', or 'html'."
                )
            value = normalized
        super().__setattr__(name, value)

    def _setup(self) -> None:
        """Discovers and imports the user settings module specified by ROUTLY_SETTINGS_MODULE."""
        cwd: str = os.getcwd()
        if cwd not in sys.path:
            sys.path.insert(0, cwd)

        settings_module: str = os.environ.get("ROUTLY_SETTINGS_MODULE", "settings")

        try:
            user_settings = importlib.import_module(settings_module)

            for key in dir(user_settings):
                if key.isupper():
                    setattr(self, key, getattr(user_settings, key))
            self._loaded_module = settings_module
        except ImportError:
            pass


settings: Settings = Settings()
