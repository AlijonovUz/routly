from typing import Any, Callable, Dict, List, Optional, Tuple, Union, Iterable
from routly.routing.route import Route


def _normalize_prefix(prefix: str) -> str:
    """Normalize a URL prefix to start with '/' and omit trailing '/'."""
    cleaned = prefix.strip("/")
    return f"/{cleaned}" if cleaned else ""


def _join_paths(prefix: str, path: str) -> str:
    """Combines a URL prefix and a route path into a clean normalized path."""
    norm_prefix = _normalize_prefix(prefix)
    if not path:
        return norm_prefix or "/"

    norm_path = path if path.startswith("/") else f"/{path}"
    return f"{norm_prefix}{norm_path}" if norm_prefix else norm_path


class Router:
    """HTTP router that manages route registrations and URL resolution."""

    def __init__(self, prefix: str = "") -> None:
        """Initializes a router with an optional URL prefix and route list."""
        self.prefix: str = _normalize_prefix(prefix)
        self.routes: List[Route] = []

    def add_route(
        self, path: str, handler: Callable[..., Any], method: str = "GET"
    ) -> None:
        """Registers a route for a specific URL path and HTTP method."""
        method = method.upper()
        full_path = _join_paths(self.prefix, path)

        assert not any(
            route.path == full_path and route.method == method for route in self.routes
        ), f"Duplicate route: {method} {full_path}"

        self.routes.append(Route(full_path, handler, method))

    def route(
        self,
        path: str,
        method: Union[str, Iterable[str]] = "GET",
        methods: Optional[Iterable[str]] = None,
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a route handler function."""
        if methods is not None:
            target_methods: Iterable[str] = (
                [methods] if isinstance(methods, str) else methods
            )
        elif isinstance(method, str):
            target_methods = [method]
        else:
            target_methods = method

        def wrapper(handler: Callable[..., Any]) -> Callable[..., Any]:
            for http_method in target_methods:
                self.add_route(path, handler, http_method)
            return handler

        return wrapper

    def include_router(self, router: "Router", prefix: str = "") -> None:
        """Mounts all routes from another Router instance with an optional prefix."""
        if router is self:
            raise ValueError("Cannot include a router into itself.")

        for route in router.routes:
            full_path = _join_paths(prefix, route.path)
            self.add_route(full_path, route.handler, method=route.method)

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
