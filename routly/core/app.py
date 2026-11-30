from typing import Any, Callable, Dict, Iterable, Optional, Type, Union
from whitenoise import WhiteNoise

from routly.conf import settings
from routly.exceptions import (
    HttpException,
    InternalServerError,
    MethodNotAllowed,
    NotFound,
    render_exception,
)
from routly.http import Request, Response, build_response, current_request
from routly.middleware import BaseMiddleware, MiddlewareManager
from routly.routing import Router
from routly.templating import TemplateEngine


class RoutlyApp(Router):
    """Central WSGI application class for Routly microframework."""

    def __init__(self) -> None:
        """Initializes the template engine, middleware pipeline, and WhiteNoise static serving."""
        super().__init__()
        self.templates: TemplateEngine = TemplateEngine()
        self.middleware: MiddlewareManager = MiddlewareManager()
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
        """WSGI interface entry point, delegating to the wrapped WSGI pipeline."""
        return self.wsgi_app(environ, start_response)

    def _dispatch(
        self, environ: Dict[str, Any], start_response: Callable[..., Any]
    ) -> Iterable[bytes]:
        """Dispatches an incoming WSGI request, executes handle_request, and starts response."""
        request = Request(environ)
        response = self.handle_request(request)
        return response(environ, start_response)

    def handle_request(self, request: Request) -> Response:
        """Processes an incoming HTTP request through middleware, route resolution, and handlers."""
        current_request.set(request)

        try:
            response = self.middleware.process_request(request)
            if response is not None:
                return self.middleware.process_response(request, build_response(response))

            handler, kwargs, error = self.resolve(request.path, request.method)

            if error == 405:
                raise MethodNotAllowed()

            if error == 404 or handler is None:
                raise NotFound()

            response = build_response(handler(request, **kwargs))
        except HttpException as exc:
            response = render_exception(request, exc)

        except Exception as exc:
            response = render_exception(request, InternalServerError(exc=exc))

        return self.middleware.process_response(request, response)

    def template(
        self, template_name: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Renders a Jinja2 template with context data."""
        return self.templates.render(template_name, context)

    def add_middleware(
        self, middleware: Union[Type[BaseMiddleware], BaseMiddleware, str]
    ) -> None:
        """Registers a middleware class, instance, or dotted import string."""
        self.middleware.add(middleware)
