import time
from datetime import datetime
from typing import Any, Optional

from routly.conf import settings
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware
from routly.utils import get_client_ip

RESET_COLOR: str = "\033[0m"


def _status_color(status_code: int) -> str:
    """Returns an ANSI color escape sequence corresponding to an HTTP status code."""
    if status_code < 300:
        return "\033[92m"
    if status_code < 400:
        return "\033[96m"
    if status_code < 500:
        return "\033[93m"
    return "\033[91m"


class LoggingMiddleware(BaseMiddleware):
    """Logs incoming HTTP requests with status code, duration, and client IP address."""

    @property
    def enabled(self) -> bool:
        """Whether request console logging is enabled."""
        return getattr(settings, "LOGGING_ENABLED", True)

    @property
    def use_colors(self) -> bool:
        """Whether ANSI status colors are included in log output."""
        return getattr(settings, "LOGGING_COLORS", True)

    def process_request(self, request: Request) -> Optional[Any]:
        """Records the start timestamp before request processing."""
        if self.enabled:
            request._log_start_time = time.perf_counter()
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        """Formats and emits a single-line summary log for the completed HTTP request."""
        if not self.enabled:
            return response

        start_time = getattr(request, "_log_start_time", None)
        duration_ms = (
            (time.perf_counter() - start_time) * 1000 if start_time is not None else 0.0
        )
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        client_ip = get_client_ip(request)
        status_text = response.status

        if self.use_colors:
            color = _status_color(response.status_code)
            status_display = f"{color}{status_text}{RESET_COLOR}"
        else:
            status_display = status_text

        print(
            f"[{timestamp}] {status_display}  {request.method} {request.path} ({duration_ms:.2f} ms) - {client_ip}",
            flush=True,
        )
        return response
