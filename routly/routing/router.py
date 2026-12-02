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

    def __init__(
        self,
        prefix: str = "",
        dependencies: Optional[Iterable[Callable[..., Any]]] = None,
    ) -> None:
        """Initializes a router with an optional URL prefix and route list."""
        self.prefix: str = _normalize_prefix(prefix)
        self.dependencies: List[Callable[..., Any]] = list(dependencies or [])
        self.routes: List[Route] = []

    def add_route(
        self,
        path: str,
        handler: Callable[..., Any],
        method: str = "GET",
        dependencies: Optional[Iterable[Callable[..., Any]]] = None,
    ) -> None:
        """Registers a route for a specific URL path and HTTP method."""
        method = method.upper()
        full_path = _join_paths(self.prefix, path)
        combined_deps = [*self.dependencies, *(dependencies or [])]

        assert not any(
            route.path == full_path and route.method == method for route in self.routes
        ), f"Duplicate route: {method} {full_path}"

        self.routes.append(
            Route(full_path, handler, method, dependencies=combined_deps)
        )

    def route(
        self,
        path: str,
        method: Union[str, Iterable[str]] = "GET",
        methods: Optional[Iterable[str]] = None,
        dependencies: Optional[Iterable[Callable[..., Any]]] = None,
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
                self.add_route(path, handler, http_method, dependencies=dependencies)
            return handler

        return wrapper

    def include_router(
        self,
        router: "Router",
        prefix: str = "",
        dependencies: Optional[Iterable[Callable[..., Any]]] = None,
    ) -> None:
        """Mounts all routes from another Router instance with an optional prefix."""
        if router is self:
            raise ValueError("Cannot include a router into itself.")

        extra_deps = list(dependencies or [])
        for route in router.routes:
            full_path = _join_paths(prefix, route.path)
            combined_deps = [*extra_deps, *route.dependencies]
            self.add_route(
                full_path,
                route.handler,
                method=route.method,
                dependencies=combined_deps,
            )

    def get(
        self, path: str, dependencies: Optional[Iterable[Callable[..., Any]]] = None
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a GET route handler."""
        return self.route(path, method="GET", dependencies=dependencies)

    def post(
        self, path: str, dependencies: Optional[Iterable[Callable[..., Any]]] = None
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a POST route handler."""
        return self.route(path, method="POST", dependencies=dependencies)

    def put(
        self, path: str, dependencies: Optional[Iterable[Callable[..., Any]]] = None
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a PUT route handler."""
        return self.route(path, method="PUT", dependencies=dependencies)

    def patch(
        self, path: str, dependencies: Optional[Iterable[Callable[..., Any]]] = None
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a PATCH route handler."""
        return self.route(path, method="PATCH", dependencies=dependencies)

    def delete(
        self, path: str, dependencies: Optional[Iterable[Callable[..., Any]]] = None
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for registering a DELETE route handler."""
        return self.route(path, method="DELETE", dependencies=dependencies)

    def get_allowed_methods(self, request_path: str) -> List[str]:
        """Returns sorted HTTP methods registered for a given request path."""
        allowed: List[str] = []
        for route in self.routes:
            if route.match_path(request_path) is not None:
                if route.method not in allowed:
                    allowed.append(route.method)
                if route.method == "GET" and "HEAD" not in allowed:
                    allowed.append("HEAD")
        return allowed

    def resolve_route(
        self, request_path: str, request_method: str
    ) -> Tuple[Optional[Route], Dict[str, Any], Optional[int]]:
        """Resolves a request path and method against registered Route objects."""
        method = request_method.upper()
        path_exists = False
        head_fallback: Optional[Tuple[Route, Dict[str, Any]]] = None

        for route in self.routes:
            kwargs = route.match_path(request_path)
            if kwargs is not None:
                path_exists = True
                if route.method == method:
                    return route, kwargs, None
                if method == "HEAD" and route.method == "GET" and head_fallback is None:
                    head_fallback = (route, kwargs)

        if head_fallback is not None:
            return head_fallback[0], head_fallback[1], None

        if path_exists:
            return None, {}, 405

        return None, {}, 404

    def resolve(
        self, request_path: str, request_method: str
    ) -> Tuple[Optional[Callable[..., Any]], Dict[str, Any], Optional[int]]:
        """Resolves a request path and method against registered routes."""
        route, kwargs, error = self.resolve_route(request_path, request_method)
        handler = route.handler if route is not None else None
        return handler, kwargs, error
