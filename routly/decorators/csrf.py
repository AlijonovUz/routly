from typing import Any

from routly.http import Request


def csrf_exempt(target: Any) -> Any:
    """Marks a view handler or router guard scope as exempt from CSRF validation."""
    if isinstance(target, Request):
        return None
    if callable(target):
        setattr(target, "_csrf_exempt", True)
        return target
    raise TypeError("Expected a Request or view handler callable.")
