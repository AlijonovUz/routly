import time
from typing import Any, Optional
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware


class ProcessTimeMiddleware(BaseMiddleware):
    """Calculates request processing duration and attaches the X-Process-Time header."""

    def process_request(self, request: Request) -> Optional[Any]:
        """Records high-precision start timestamp before route handling."""
        request._start_time = time.perf_counter()
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        """Calculates elapsed time and attaches X-Process-Time header to the response."""
        if hasattr(request, "_start_time"):
            duration: float = time.perf_counter() - request._start_time
            response.headers["X-Process-Time"] = f"{duration:.4f}s"
            request.process_time = duration
        return response
