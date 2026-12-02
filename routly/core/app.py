import atexit
import os
from pathlib import Path
import threading
from typing import Any, Callable, Dict, Iterable, List, Optional, Type, Union
from whitenoise import WhiteNoise

from routly.conf import settings
from routly.exceptions import (
    HttpException,
    InternalServerError,
    MethodNotAllowed,
    NotFound,
    render_exception,
)
from routly.http import FileResponse, Request, Response, build_response, current_request
from routly.middleware import BaseMiddleware, MiddlewareManager
from routly.routing import Router
from routly.templating import TemplateEngine

ErrorKey = Union[int, Type[Exception]]


class RoutlyApp(Router):
    """Central WSGI application class for the Routly microframework."""

    def __init__(self) -> None:
        """Initializes settings, templates, middleware, lifecycle hooks, and error handlers."""
        super().__init__()
        target_module = os.environ.get("ROUTLY_SETTINGS_MODULE")
        if target_module and target_module != getattr(settings, "_loaded_module", None):
            settings._setup()

        self.templates: TemplateEngine = TemplateEngine()
        self.middleware: MiddlewareManager = MiddlewareManager()
        self.error_handlers: Dict[ErrorKey, Callable[..., Any]] = {}
        self._startup_handlers: List[Callable[[], Any]] = []
        self._shutdown_handlers: List[Callable[[], Any]] = []
        self._started: bool = False
        self._lifecycle_lock: threading.Lock = threading.Lock()
        self.wsgi_app: Callable[..., Iterable[bytes]] = self._dispatch

        static_root = getattr(settings, "STATIC_ROOT", None)
        if static_root:
            self.wsgi_app = WhiteNoise(
                self.wsgi_app,
                root=str(static_root),
                prefix=getattr(settings, "STATIC_URL", "/static/"),
            )

    def __call__(
        self, environ: Dict[str, Any], start_response: Callable[..., Any]
    ) -> Iterable[bytes]:
        """WSGI entry point that ensures startup hooks run and dispatches the request."""
        self.startup()
        return self.wsgi_app(environ, start_response)

    def startup(self) -> None:
        """Executes registered startup handlers once in a thread-safe manner."""
        if self._started:
            return

        with self._lifecycle_lock:
            if self._started:
                return
            for handler in self._startup_handlers:
                handler()
            self._started = True

    def shutdown(self) -> None:
        """Executes registered shutdown handlers once if the application has started."""
        if not self._started:
            return

        with self._lifecycle_lock:
            if not self._started:
                return
            for handler in self._shutdown_handlers:
                handler()
            self._started = False

    def on_startup(
        self, func: Optional[Callable[[], Any]] = None
    ) -> Callable[..., Any]:
        """Decorator that registers a callback to run when the application starts."""

        def decorator(fn: Callable[[], Any]) -> Callable[[], Any]:
            self._startup_handlers.append(fn)
            return fn

        return decorator(func) if func is not None else decorator

    def on_shutdown(
        self, func: Optional[Callable[[], Any]] = None
    ) -> Callable[..., Any]:
        """Decorator that registers a callback to run when the application shuts down."""

        def decorator(fn: Callable[[], Any]) -> Callable[[], Any]:
            if not self._shutdown_handlers:
                atexit.register(self.shutdown)
            self._shutdown_handlers.append(fn)
            return fn

        return decorator(func) if func is not None else decorator

    def add_error_handler(
        self, code_or_exc: ErrorKey, handler: Callable[..., Any]
    ) -> None:
        """Registers a custom handler for an HTTP status code or exception class."""
        self.error_handlers[code_or_exc] = handler

    def error_handler(
        self, code_or_exc: ErrorKey
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator that registers a custom handler for a status code or exception."""

        def decorator(handler: Callable[..., Any]) -> Callable[..., Any]:
            self.add_error_handler(code_or_exc, handler)
            return handler

        return decorator

    def template(
        self, template_name: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Renders a Jinja2 template with optional context data."""
        return self.templates.render(template_name, context)

    def add_middleware(
        self, middleware: Union[Type[BaseMiddleware], BaseMiddleware, str]
    ) -> None:
        """Registers a middleware class, instance, or dotted import path."""
        self.middleware.add(middleware)

    def handle_request(self, request: Request) -> Response:
        """Processes an HTTP request through middleware, routing, view handlers, and error handling."""
        token = current_request.set(request)
        request._routly_app = self

        try:
            self.startup()

            try:
                response = self.middleware.process_request(request)
                if response is not None:
                    return self.middleware.process_response(
                        request, build_response(response)
                    )

                route, kwargs, error = self.resolve_route(request.path, request.method)

                if error == 405:
                    allowed = self.get_allowed_methods(request.path)
                    headers = {"Allow": ", ".join(allowed)} if allowed else None
                    raise MethodNotAllowed(headers=headers)

                if error == 404 or route is None:
                    media_response = self._serve_media_file(request)
                    if media_response is not None:
                        return self.middleware.process_response(
                            request, media_response
                        )
                    raise NotFound()

                guard_response = self._run_guards(request, route.dependencies)
                if guard_response is not None:
                    response = guard_response
                else:
                    response = build_response(route.handler(request, **kwargs))
            except Exception as exc:
                response = self._handle_exception(request, exc)

            return self.middleware.process_response(request, response)
        finally:
            current_request.reset(token)

    def _dispatch(
        self, environ: Dict[str, Any], start_response: Callable[..., Any]
    ) -> Iterable[bytes]:
        """Converts WSGI environ to Request, executes handle_request, and emits response."""
        request = Request(environ)
        response = self.handle_request(request)
        return response(environ, start_response)

    def _serve_media_file(self, request: Request) -> Optional[Response]:
        """Serves uploaded media files from MEDIA_ROOT using FileResponse."""
        if request.method.upper() not in ("GET", "HEAD"):
            return None

        media_root = getattr(settings, "MEDIA_ROOT", None)
        if not media_root:
            return None

        media_url = str(getattr(settings, "MEDIA_URL", "/media/")).strip("/")
        if not media_url:
            return None

        prefix = f"/{media_url}/"
        if not request.path.startswith(prefix):
            return None

        rel_path = request.path[len(prefix) :].lstrip("/")
        if not rel_path:
            return None

        root_path = Path(media_root).resolve()
        target_path = (root_path / rel_path).resolve()
        if not target_path.is_relative_to(root_path) or not target_path.is_file():
            return None

        return FileResponse(target_path)

    def _run_guards(
        self, request: Request, dependencies: Iterable[Callable[..., Any]]
    ) -> Optional[Response]:
        """Executes route guard callables in order, returning an early Response if triggered."""
        for guard in dependencies:
            result = guard(request)
            if result is not None:
                return build_response(result)
        return None

    def _find_error_handler(self, exc: Exception) -> Optional[Callable[..., Any]]:
        """Finds the most specific custom error handler matching an exception or HTTP status code."""
        for cls in type(exc).__mro__:
            if cls in self.error_handlers:
                return self.error_handlers[cls]

        if isinstance(exc, HttpException):
            return self.error_handlers.get(exc.status_code)

        return self.error_handlers.get(500)

    def _handle_exception(self, request: Request, exc: Exception) -> Response:
        """Dispatches an exception to a custom handler or falls back to default error rendering."""
        handler = self._find_error_handler(exc)
        if handler is not None:
            try:
                result = handler(request, exc)
                if isinstance(result, (Response, tuple)):
                    return build_response(result)

                response = build_response(result)
                response.status_code = (
                    exc.status_code if isinstance(exc, HttpException) else 500
                )
                return response
            except Exception as handler_exc:
                return render_exception(request, InternalServerError(exc=handler_exc))

        if isinstance(exc, HttpException):
            return render_exception(request, exc)

        return render_exception(request, InternalServerError(exc=exc))
