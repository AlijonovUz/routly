import base64
import hashlib
import hmac
import json
import secrets
from typing import Any, Dict, Optional
from routly.conf import settings
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware
from routly.stores import BaseSessionStore, StoreResolver


class SessionMiddleware(BaseMiddleware):
    """Provides tamper-proof cookie or server-side sessions backed by HMAC-SHA256."""

    def __init__(self, store: Optional[BaseSessionStore] = None) -> None:
        """Initializes SessionMiddleware with an optional server-side store."""
        self._store_resolver: StoreResolver = StoreResolver(
            "SESSION_STORE", explicit_store=store
        )

    @property
    def store(self) -> Optional[BaseSessionStore]:
        """Returns configured server-side session store, or None for signed cookies."""
        return self._store_resolver.get()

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
        """Computes the HMAC-SHA256 hex digest for the serialized session payload."""
        key: bytes = self.secret_key.encode("utf-8")
        return hmac.new(key, data_str.encode("utf-8"), hashlib.sha256).hexdigest()

    def _set_cookie(self, response: Response, value: str) -> None:
        """Writes the signed session cookie using configured security flags."""
        response.set_cookie(
            self.cookie_name,
            value,
            max_age=self.max_age,
            path=self.path,
            httponly=self.httponly,
            samesite=self.samesite,
            secure=self.secure,
        )

    def process_request(self, request: Request) -> Optional[Any]:
        """Loads session data from server store or verifies signed cookie payload."""
        cookie_val: Optional[str] = request.cookies.get(self.cookie_name)
        session_data: Dict[str, Any] = {}
        active_store = self.store

        if cookie_val and "." in cookie_val:
            payload_part, sig = cookie_val.split(".", 1)
            expected_sig: str = self._sign(payload_part)
            if hmac.compare_digest(sig, expected_sig):
                if active_store is not None:
                    session_data = active_store.load(payload_part)
                    request._session_id = payload_part
                else:
                    try:
                        padded: str = payload_part + "=" * (-len(payload_part) % 4)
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
        """Saves session changes to active store/cookie or deletes cookie if cleared."""
        if not hasattr(request, "session"):
            return response

        current_session: str = json.dumps(request.session, sort_keys=True)
        initial_session: str = getattr(request, "_initial_session", "{}")
        if current_session == initial_session:
            return response

        active_store = self.store
        if active_store is not None:
            session_id: Optional[str] = getattr(request, "_session_id", None)
            if request.session:
                if not session_id:
                    session_id = secrets.token_urlsafe(32)
                active_store.save(session_id, request.session, self.max_age)
                self._set_cookie(response, f"{session_id}.{self._sign(session_id)}")
            elif initial_session != "{}":
                if session_id:
                    active_store.delete(session_id)
                response.delete_cookie(self.cookie_name, path=self.path)
            return response

        if request.session:
            raw_json_bytes: bytes = json.dumps(request.session).encode("utf-8")
            data_b64: str = (
                base64.urlsafe_b64encode(raw_json_bytes).decode("ascii").rstrip("=")
            )
            self._set_cookie(response, f"{data_b64}.{self._sign(data_b64)}")
        elif initial_session != "{}":
            response.delete_cookie(self.cookie_name, path=self.path)

        return response
