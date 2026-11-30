from typing import Any, Optional
from routly.http import Request, Response


class BaseMiddleware:
    """Base class for all Routly middleware components."""

    def process_request(self, request: Request) -> Optional[Any]:
        """Called on incoming request before routing. Return a Response to short-circuit, or None to continue."""
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        """Called on outgoing response in reverse middleware order."""
        return response
