from collections.abc import Iterable
from routly.http import Request


def get_client_ip(request: Request) -> str:
    """Extracts the client IP address from X-Forwarded-For or WSGI remote addr."""
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client_addr or "127.0.0.1"


def matches_path_pattern(path: str, patterns: Iterable[str]) -> bool:
    """Returns True if path matches an exact entry or trailing-wildcard pattern."""
    for pattern in patterns:
        if pattern == path:
            return True
        if pattern.endswith("*") and path.startswith(pattern[:-1]):
            return True
    return False
