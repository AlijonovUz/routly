import base64
import hashlib
import hmac
import json
from typing import Any, Dict, Optional
from routly.conf import settings
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware


class SessionMiddleware(BaseMiddleware):
    """Provides secure, tamper-proof signed cookie sessions using HMAC-SHA256."""

    @property
    def secret_key(self) -> str:
        """Secret key used to cryptographically sign session cookies."""
        return getattr(settings, "SECRET_KEY", "routly-secret-key-default")

    @property
    def cookie_name(self) -> str:
        """Name of the session cookie."""
        return getattr(settings, "SESSION_COOKIE_NAME", "session")

    @property
    def max_age(self) -> int:
        """Session cookie max-age in seconds (default 14 days)."""
        return getattr(settings, "SESSION_COOKIE_MAX_AGE", 1209600)

    @property
    def path(self) -> str:
        """Session cookie path."""
        return getattr(settings, "SESSION_COOKIE_PATH", "/")

    @property
    def httponly(self) -> bool:
        """Whether the HttpOnly cookie flag is set."""
        return getattr(settings, "SESSION_COOKIE_HTTPONLY", True)

    @property
    def samesite(self) -> str:
        """SameSite cookie attribute (e.g. 'Lax', 'Strict')."""
        return getattr(settings, "SESSION_COOKIE_SAMESITE", "Lax")

    @property
    def secure(self) -> bool:
        """Whether the session cookie requires HTTPS."""
        return getattr(settings, "SESSION_COOKIE_SECURE", False)

    def _sign(self, data_str: str) -> str:
        """Computes the HMAC-SHA256 hex digest for the serialized session data."""
        key: bytes = self.secret_key.encode("utf-8")
        return hmac.new(key, data_str.encode("utf-8"), hashlib.sha256).hexdigest()

    def process_request(self, request: Request) -> Optional[Any]:
        """Loads and verifies the signed session cookie, populating request.session."""
        cookie_val: Optional[str] = request.cookies.get(self.cookie_name)
        session_data: Dict[str, Any] = {}

        if cookie_val and "." in cookie_val:
            data_b64, sig = cookie_val.split(".", 1)
            expected_sig: str = self._sign(data_b64)
            if hmac.compare_digest(sig, expected_sig):
                try:
                    padded: str = data_b64 + "=" * (-len(data_b64) % 4)
                    raw_json: str = base64.urlsafe_b64decode(
                        padded.encode("ascii")
                    ).decode("utf-8")
                    loaded = json.loads(raw_json)
                    if isinstance(loaded, dict):
                        session_data = loaded
                except Exception:
                    session_data = {}

        request.session = session_data
        request._initial_session = json.dumps(session_data, sort_keys=True)
        return None

    def process_response(self, request: Request, response: Response) -> Response:
        """Saves session changes to signed cookie or deletes it if cleared."""
        if not hasattr(request, "session"):
            return response

        current_session: str = json.dumps(request.session, sort_keys=True)
        initial_session: str = getattr(request, "_initial_session", "{}")

        if current_session != initial_session:
            if request.session:
                raw_json_bytes: bytes = json.dumps(request.session).encode("utf-8")
                data_b64: str = (
                    base64.urlsafe_b64encode(raw_json_bytes).decode("ascii").rstrip("=")
                )
                sig: str = self._sign(data_b64)
                cookie_val: str = f"{data_b64}.{sig}"
                response.set_cookie(
                    self.cookie_name,
                    cookie_val,
                    max_age=self.max_age,
                    path=self.path,
                    httponly=self.httponly,
                    samesite=self.samesite,
                    secure=self.secure,
                )
            elif initial_session != "{}":
                response.delete_cookie(self.cookie_name, path=self.path)

        return response
