from typing import Any, Callable, Dict
from markupsafe import Markup
from routly.conf import settings
from routly.http import current_request


def static(path: str) -> str:
    """Generates the absolute URL path for a static asset using STATIC_URL."""
    prefix: str = getattr(settings, "STATIC_URL", "/static/")

    if not prefix.endswith("/"):
        prefix += "/"

    if path.startswith("/"):
        path = path[1:]

    return f"{prefix}{path}"


def csrf_token() -> str:
    """Retrieves the current request's CSRF token string."""
    request = current_request.get()
    if request and hasattr(request, "csrf_token"):
        return str(request.csrf_token)
    return ""


def csrf_input() -> Markup:
    """Generates a safe HTML hidden input field containing the current CSRF token."""
    token: str = csrf_token()
    return Markup(f"<input type='hidden' name='csrf_token' value='{token}'>")


DEFAULT_HELPERS: Dict[str, Callable[..., Any]] = {
    "static": static,
    "csrf_token": csrf_token,
    "csrf_input": csrf_input,
}
