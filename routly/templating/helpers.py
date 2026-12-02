from typing import Any, Callable, Dict
from markupsafe import Markup
from routly.conf import settings
from routly.http import current_request


def _build_asset_url(setting_name: str, default_prefix: str, path: str) -> str:
    """Builds an absolute asset URL path from a configured settings prefix."""
    prefix: str = getattr(settings, setting_name, default_prefix)

    if not prefix.endswith("/"):
        prefix += "/"

    if path.startswith("/"):
        path = path[1:]

    return f"{prefix}{path}"


def static(path: str) -> str:
    """Generates the absolute URL path for a static asset using STATIC_URL."""
    return _build_asset_url("STATIC_URL", "/static/", path)


def media(path: str) -> str:
    """Generates the absolute URL path for an uploaded media file using MEDIA_URL."""
    return _build_asset_url("MEDIA_URL", "/media/", path)


def csrf_token() -> str:
    """Retrieves the current request's CSRF token string."""
    request = current_request.get()
    if request and hasattr(request, "csrf_token"):
        return str(request.csrf_token)
    return ""


def csrf_input() -> Markup:
    """Generates a safe HTML hidden input field containing the current CSRF token."""
    token: str = csrf_token()
    return Markup("<input type='hidden' name='csrf_token' value='{}'>").format(token)


DEFAULT_HELPERS: Dict[str, Callable[..., Any]] = {
    "static": static,
    "media": media,
    "csrf_token": csrf_token,
    "csrf_input": csrf_input,
}
