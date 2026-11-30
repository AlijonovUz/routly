import importlib
from typing import Any, List, Optional, Type, Union
from routly.conf import settings
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware


class MiddlewareManager:
    """Manages the registration, execution order, and lifecycle of middlewares."""

    def __init__(self) -> None:
        """Initializes the manager and loads configured middlewares from settings."""
        self.middlewares: List[BaseMiddleware] = []
        self._load_from_settings()

    def _load_from_settings(self) -> None:
        """Loads and instantiates middleware classes listed in settings.MIDDLEWARE."""
        middleware_list: List[str] = getattr(settings, "MIDDLEWARE", [])
        for middleware in middleware_list:
            self.add(middleware)

    def add(self, middleware: Union[Type[BaseMiddleware], BaseMiddleware, str]) -> None:
        """Registers a middleware by instance, class, or dotted import string."""
        if isinstance(middleware, str):
            module_path, class_name = middleware.rsplit(".", 1)
            module = importlib.import_module(module_path)
            middleware_cls = getattr(module, class_name)
            self.middlewares.append(middleware_cls())
        elif isinstance(middleware, type):
            self.middlewares.append(middleware())
        else:
            self.middlewares.append(middleware)

    def process_request(self, request: Request) -> Optional[Any]:
        """Runs process_request forward through registered middlewares."""
        for middleware in self.middlewares:
            if hasattr(middleware, "process_request"):
                response = middleware.process_request(request)
                if response is not None:
                    return response
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        """Runs process_response in reverse order through registered middlewares."""
        for middleware in reversed(self.middlewares):
            if hasattr(middleware, "process_response"):
                response = middleware.process_response(request, response)
        return response
