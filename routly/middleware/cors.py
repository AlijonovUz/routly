from typing import Any, List, Optional
from routly.conf import settings
from routly.exceptions import Forbidden
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware


class CorsMiddleware(BaseMiddleware):
    """Handles Cross-Origin Resource Sharing (CORS) preflight and response headers."""

    @property
    def allowed_origins(self) -> List[str]:
        """List of allowed origins, defaults to ['*']."""
        return getattr(settings, "CORS_ALLOWED_ORIGINS", ["*"])

    @property
    def allow_methods(self) -> List[str]:
        """List of allowed HTTP methods for CORS."""
        return getattr(
            settings,
            "CORS_ALLOWED_METHODS",
            ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        )

    @property
    def allow_headers(self) -> List[str]:
        """List of allowed request headers."""
        return getattr(settings, "CORS_ALLOWED_HEADERS", ["*"])

    @property
    def allow_credentials(self) -> bool:
        """Whether credentials (cookies, auth headers) are supported."""
        return getattr(settings, "CORS_ALLOWED_CREDENTIALS", False)

    @property
    def max_age(self) -> int:
        """Access-Control-Max-Age in seconds."""
        return getattr(settings, "CORS_MAX_AGE", 86400)

    @property
    def expose_headers(self) -> List[str]:
        """Response headers exposed to browser scripts via Access-Control-Expose-Headers."""
        return getattr(settings, "CORS_EXPOSE_HEADERS", [])

    def _is_origin_allowed(self, origin: str) -> bool:
        """Checks if a given origin is permitted by configuration."""
        if not origin:
            return False

        if "*" in self.allowed_origins:
            return True

        return origin in self.allowed_origins

    def process_request(self, request: Request) -> Optional[Any]:
        """Intercepts CORS preflight OPTIONS requests and responds with allowed headers."""
        origin = request.headers.get("Origin")

        if request.method == "OPTIONS" and origin:
            if not self._is_origin_allowed(origin):
                raise Forbidden("CORS Origin Not Allowed")

            response = Response()
            self._apply_cors_headers(request, response, origin, is_preflight=True)
            return response
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        """Attaches Access-Control headers to outgoing responses if origin is allowed."""
        origin = request.headers.get("Origin")
        if origin and self._is_origin_allowed(origin):
            self._apply_cors_headers(request, response, origin)
        return response

    def _apply_cors_headers(
        self,
        request: Request,
        response: Response,
        origin: str,
        is_preflight: bool = False,
    ) -> None:
        """Applies configured CORS headers to the response."""
        if self.allow_credentials:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Credentials"] = "true"
        else:
            if "*" in self.allowed_origins:
                response.headers["Access-Control-Allow-Origin"] = "*"
            else:
                response.headers["Access-Control-Allow-Origin"] = origin

        if "Vary" in response.headers:
            if "Origin" not in response.headers["Vary"]:
                response.headers["Vary"] += ", Origin"
        else:
            response.headers["Vary"] = "Origin"

        if is_preflight:
            response.headers["Access-Control-Allow-Methods"] = ", ".join(
                self.allow_methods
            )

            req_headers = request.headers.get("Access-Control-Request-Headers")
            if "*" in self.allow_headers:
                response.headers["Access-Control-Allow-Headers"] = req_headers or "*"
            else:
                response.headers["Access-Control-Allow-Headers"] = ", ".join(
                    self.allow_headers
                )

            response.headers["Access-Control-Max-Age"] = str(self.max_age)
        elif self.expose_headers:
            response.headers["Access-Control-Expose-Headers"] = ", ".join(
                self.expose_headers
            )
