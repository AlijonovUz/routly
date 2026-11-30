from typing import Any, Callable, Dict, List, Optional, Tuple
from routly.routing.route import Route


class Router:
    """HTTP router that manages route registrations and URL resolution."""

    def __init__(self) -> None:
        """Initializes an empty router with a list of routes."""
        self.routes: List[Route] = []

    def add_route(self, path: str, handler: Callable[..., Any], method: str = "GET") -> None:
        """Registers a route for a specific URL path and HTTP method."""
        method = method.upper()

        assert not any(
            route.path == path and route.method == method for route in self.routes
        ), f"Duplicate route: {method} {path}"

        self.routes.append(Route(path, handler, method))

    def route(
        self, path: str, method: str = "GET"
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a route handler function."""
        def wrapper(handler: Callable[..., Any]) -> Callable[..., Any]:
            self.add_route(path, handler, method)
            return handler

        return wrapper

    def get(self, path: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a GET route handler."""
        return self.route(path, method="GET")

    def post(self, path: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a POST route handler."""
        return self.route(path, method="POST")

    def put(self, path: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a PUT route handler."""
        return self.route(path, method="PUT")

    def patch(self, path: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a PATCH route handler."""
        return self.route(path, method="PATCH")

    def delete(self, path: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a DELETE route handler."""
        return self.route(path, method="DELETE")

    def resolve(
        self, request_path: str, request_method: str
    ) -> Tuple[Optional[Callable[..., Any]], Dict[str, Any], Optional[int]]:
        """Resolves a request path and method against registered routes.

        Returns:
            Tuple of (handler, kwargs, error_code).
            If no match: (None, {}, 404).
            If path matches but method disallowed: (None, {}, 405).
            If matched: (handler, kwargs, None).
        """
        path_exists = False

        for route in self.routes:
            kwargs = route.match_path(request_path)
            if kwargs is not None:
                path_exists = True
                if route.method == request_method.upper():
                    return route.handler, kwargs, None

        if path_exists:
            return None, {}, 405

        return None, {}, 404
