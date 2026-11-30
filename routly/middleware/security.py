from typing import Any, List, Optional
from routly.conf import settings
from routly.exceptions import BadRequest
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware


class SecurityMiddleware(BaseMiddleware):
    """Enforces host header validation and attaches standard HTTP security headers to responses."""

    @property
    def allowed_hosts(self) -> List[str]:
        """List of permitted host names or patterns."""
        return getattr(settings, "ALLOWED_HOSTS", ["*"])

    @property
    def content_type_nosniff(self) -> bool:
        """Whether to set X-Content-Type-Options: nosniff."""
        return getattr(settings, "SECURE_CONTENT_TYPE_NOSNIFF", True)

    @property
    def frame_options(self) -> Optional[str]:
        """Value for X-Frame-Options header (e.g. 'DENY', 'SAMEORIGIN')."""
        return getattr(settings, "SECURE_FRAME_OPTIONS", "DENY")

    @property
    def referrer_policy(self) -> Optional[str]:
        """Value for Referrer-Policy header."""
        return getattr(
            settings,
            "SECURE_REFERRER_POLICY",
            getattr(settings, "SECURE_REFERER_POLICY", "same-origin"),
        )

    @property
    def hsts_seconds(self) -> int:
        """Strict-Transport-Security max-age in seconds."""
        return getattr(settings, "SECURE_HSTS_SECONDS", 0)

    @property
    def hsts_include_subdomains(self) -> bool:
        """Whether to include subdomains in HSTS header."""
        return getattr(settings, "SECURE_HSTS_INCLUDE_SUBDOMAINS", False)

    def _is_host_allowed(self, host: str) -> bool:
        """Checks if a given host matches the configured ALLOWED_HOSTS."""
        if not self.allowed_hosts or "*" in self.allowed_hosts:
            return True

        if not host:
            return False

        host = host.split(":")[0].lower()

        for pattern in self.allowed_hosts:
            pattern = pattern.lower()
            if pattern == "*" or pattern == host:
                return True
            if pattern.startswith("."):
                if host == pattern[1:] or host.endswith(pattern):
                    return True
            if pattern.startswith("*."):
                if host == pattern[2:] or host.endswith(pattern[1:]):
                    return True

        return False

    def process_request(self, request: Request) -> Optional[Any]:
        """Validates incoming Host header against ALLOWED_HOSTS setting."""
        host: str = getattr(request, "domain", None) or getattr(request, "host", "")
        if not self._is_host_allowed(host):
            raise BadRequest(f"Invalid HTTP_HOST header: '{host}'.")
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        """Injects configured security headers into the outgoing response."""
        if self.content_type_nosniff:
            response.headers.setdefault("X-Content-Type-Options", "nosniff")

        if self.frame_options:
            response.headers.setdefault("X-Frame-Options", self.frame_options)

        if self.referrer_policy:
            response.headers.setdefault("Referrer-Policy", self.referrer_policy)

        response.headers.setdefault("X-XSS-Protection", "1; mode=block")

        if self.hsts_seconds > 0:
            hsts_val = f"max-age={self.hsts_seconds}"
            if self.hsts_include_subdomains:
                hsts_val += "; includeSubDomains"
            response.headers.setdefault("Strict-Transport-Security", hsts_val)

        return response
