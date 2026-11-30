from typing import Any, Callable, Dict, Optional
from parse import parse


class Route:
    """Represents an HTTP route mapping a URL pattern to a handler function."""

    def __init__(self, path: str, handler: Callable[..., Any], method: str = "GET") -> None:
        """Initializes a route with a URL path pattern, handler, and HTTP method."""
        self.path: str = path
        self.handler: Callable[..., Any] = handler
        self.method: str = method.upper()

    def match_path(self, request_path: str) -> Optional[Dict[str, Any]]:
        """Matches a request URL path against the route pattern and extracts named parameters."""
        parsed_result = parse(self.path, request_path)
        if parsed_result is not None:
            return parsed_result.named
        return None

    def match(self, request_path: str, request_method: str) -> Optional[Dict[str, Any]]:
        """Matches both the HTTP method and the URL path against this route."""
        if self.method != request_method.upper():
            return None

        return self.match_path(request_path)
