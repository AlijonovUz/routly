import hmac
import secrets
from typing import Any, Optional, Set

from routly.conf import settings
from routly.exceptions import Forbidden
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware

SAFE_METHODS: Set[str] = {"GET", "HEAD", "OPTIONS", "TRACE"}


class CsrfMiddleware(BaseMiddleware):
    """Provides Cross-Site Request Forgery protection using the Double Submit Cookie pattern."""

    @property
    def cookie_name(self) -> str:
        """Name of the CSRF cookie."""
        return getattr(settings, "CSRF_COOKIE_NAME", "csrftoken")

    @property
    def form_name(self) -> str:
        """Name of the CSRF token form field."""
        return "csrf_token"

    @property
    def header_name(self) -> str:
        """Name of the CSRF token HTTP header."""
        return "X-CSRFToken"

    @property
    def path(self) -> str:
        """Path attribute for the CSRF cookie."""
        return getattr(settings, "CSRF_COOKIE_PATH", "/")

    @property
    def samesite(self) -> str:
        """SameSite attribute for the CSRF cookie."""
        return getattr(settings, "CSRF_COOKIE_SAMESITE", "Lax")

    @property
    def httponly(self) -> bool:
        """Whether the CSRF cookie has HttpOnly flag."""
        return getattr(settings, "CSRF_COOKIE_HTTPONLY", False)

    @property
    def secure(self) -> bool:
        """Whether the CSRF cookie requires HTTPS."""
        return getattr(settings, "CSRF_COOKIE_SECURE", False)

    def process_request(self, request: Request) -> Optional[Any]:
        """Validates CSRF tokens on unsafe HTTP methods (POST, PUT, DELETE, PATCH)."""
        cookie_token = request.cookies.get(self.cookie_name)
        if not cookie_token:
            token = secrets.token_urlsafe(32)
        else:
            token = cookie_token

        request.csrf_token = token

        if request.method in SAFE_METHODS:
            return None

        if not cookie_token:
            raise Forbidden("CSRF cookie not set.")

        submitted_token = None
        if request.content_type in (
            "application/x-www-form-urlencoded",
            "multipart/form-data",
        ):
            submitted_token = request.POST.get(self.form_name)

        if not submitted_token:
            submitted_token = request.headers.get(
                self.header_name
            ) or request.headers.get("X-CSRF-Token")

        if not submitted_token:
            raise Forbidden("CSRF token missing.")

        if not hmac.compare_digest(cookie_token, submitted_token):
            raise Forbidden("CSRF verification failed. Token incorrect.")

        return None

    def process_response(self, request: Request, response: Response) -> Response:
        """Sets the CSRF cookie on outgoing responses if not already present."""
        if hasattr(request, "csrf_token"):
            if self.cookie_name not in request.cookies:
                response.set_cookie(
                    self.cookie_name,
                    request.csrf_token,
                    path=self.path,
                    samesite=self.samesite,
                    secure=self.secure,
                    httponly=self.httponly,
                )
        return response
