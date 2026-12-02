import traceback
from collections.abc import Iterable
from pathlib import Path
from typing import Any, Optional
from jinja2 import Template

from routly.conf import settings
from routly.exceptions.exceptions import HttpException, InternalServerError
from routly.http import Response

TEMPLATE_FILE: Path = Path(__file__).resolve().parent / "templates" / "debug.html"


def render_debug_page(
    request: Any,
    exc: Optional[Exception] = None,
    status_code: int = 500,
    status_text: str = "Server Error",
    error_title: str = "Unhandled Exception",
) -> Response:
    """Renders the Tailwind CSS dark-mode interactive debugger page with traceback details."""
    template_content = TEMPLATE_FILE.read_text(encoding="utf-8")
    template = Template(template_content, autoescape=True)

    if exc is not None:
        exc_type = type(exc).__name__
        exc_value = str(exc)
        tb_text = traceback.format_exc()
    else:
        exc_type = f"HTTP {status_code}"
        exc_value = status_text
        tb_text = None

    html = template.render(
        exc_type=exc_type,
        exc_value=exc_value,
        tb_text=tb_text,
        request=request,
        status_code=status_code,
        status_text=status_text,
        error_title=error_title,
    )

    response = Response()
    response.status_code = status_code
    response.content_type = "text/html"
    response.text = html
    return response


def _is_api_path(path: str, prefixes: Iterable[str]) -> bool:
    """Checks whether a request path falls under any configured API prefix."""
    for raw_prefix in prefixes:
        if not raw_prefix:
            continue
        cleaned = str(raw_prefix).strip("/")
        if not cleaned:
            if path.startswith("/"):
                return True
            continue
        base = f"/{cleaned}"
        if path == base or path.startswith(f"{base}/"):
            return True
    return False


def _should_render_json(request: Any) -> bool:
    """Determines if an exception response should be serialized as JSON."""
    error_format = str(getattr(settings, "ERROR_FORMAT", "auto")).strip().lower()
    if error_format == "json":
        return True
    if error_format == "html":
        return False

    accept = request.headers.get("Accept", "").lower()
    content_type = (request.content_type or "").lower()
    if "application/json" in accept or "application/json" in content_type:
        return True

    api_prefixes = getattr(settings, "API_PREFIXES", ["/api/"])
    if _is_api_path(getattr(request, "path", ""), api_prefixes):
        return True

    return False


def render_exception(request: Any, exc: Exception) -> Response:
    """Renders an HTTP response for an exception, handling content negotiation and debug mode."""
    if not isinstance(exc, HttpException):
        safe_message = str(exc) if getattr(settings, "DEBUG", False) else None
        http_exc = InternalServerError(message=safe_message, exc=exc)
    else:
        http_exc = exc

    code: int = http_exc.status_code
    message: str = http_exc.message
    title: str = http_exc.title
    underlying_exc: Exception = http_exc.exc or http_exc

    if _should_render_json(request):
        res = Response(status_code=code)
        res.json = {"error": title, "message": message, "status_code": code}
        res.content_type = "application/json"
    elif getattr(settings, "DEBUG", False):
        res = render_debug_page(
            request,
            exc=underlying_exc,
            status_code=code,
            status_text=message,
            error_title=title,
        )
    else:
        res = Response(message, status_code=code)

    if http_exc.headers:
        res.headers.update(http_exc.headers)

    return res
