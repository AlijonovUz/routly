import functools
import hmac
from typing import Any, Callable, Dict, Iterable, List, Optional, Union

from routly.conf import settings
from routly.exceptions import Forbidden, Unauthorized
from routly.http import Request, Response, redirect


def _get_session_dict(request: Request) -> Dict[str, Any]:
    """Safely extracts request.session dictionary if SessionMiddleware is active."""
    session = getattr(request, "session", None)
    return session if isinstance(session, dict) else {}


def _is_request_authenticated(request: Request, session_key: str = "user_id") -> bool:
    """Checks authentication state via request.user or request.session."""
    user = getattr(request, "user", None)
    if user is not None:
        if hasattr(user, "is_authenticated"):
            return bool(user.is_authenticated)
        return True

    return bool(_get_session_dict(request).get(session_key))


def _resolve_claim(request: Request, attr_name: str, session_key: str) -> Any:
    """Reads a user claim attribute from request.user first, falling back to session."""
    user = getattr(request, "user", None)
    if user is not None and hasattr(user, attr_name):
        return getattr(user, attr_name)
    return _get_session_dict(request).get(session_key)


def _wrap_handler(
    handler: Callable[..., Any],
    check_fn: Callable[[Request], Optional[Response]],
) -> Callable[..., Any]:
    """Wraps a view handler so check_fn executes before the handler."""

    @functools.wraps(handler)
    def wrapper(request: Request, *args: Any, **kwargs: Any) -> Any:
        early_response = check_fn(request)
        if early_response is not None:
            return early_response
        return handler(request, *args, **kwargs)

    return wrapper


def _dual_guard(
    check_fn: Callable[[Request], Optional[Response]],
    target: Any,
) -> Any:
    """Runs check_fn immediately for a Request guard, or wraps a view handler callable."""
    if isinstance(target, Request):
        return check_fn(target)
    if callable(target):
        return _wrap_handler(target, check_fn)
    raise TypeError("Expected a Request or view handler callable.")


def is_authenticated(target: Union[Request, Callable[..., Any]]) -> Any:
    """Guard and decorator requiring authentication via request.user or session."""

    def check(request: Request) -> Optional[Response]:
        if not _is_request_authenticated(request):
            raise Unauthorized("Authentication required.")
        return None

    return _dual_guard(check, target)


def login_required(
    target_or_redirect: Optional[Union[Request, Callable[..., Any], str]] = None,
    redirect_to: str = "/login",
    session_key: str = "user_id",
) -> Any:
    """Guard and decorator redirecting unauthenticated requests to a login URL."""
    target_url = (
        target_or_redirect if isinstance(target_or_redirect, str) else redirect_to
    )

    def check(request: Request) -> Optional[Response]:
        if not _is_request_authenticated(request, session_key=session_key):
            return redirect(target_url)
        return None

    if isinstance(target_or_redirect, Request) or callable(target_or_redirect):
        return _dual_guard(check, target_or_redirect)

    def guard_or_decorator(target: Union[Request, Callable[..., Any]]) -> Any:
        return _dual_guard(check, target)

    return guard_or_decorator


def require_role(
    *roles: str, session_key: str = "role"
) -> Callable[[Union[Request, Callable[..., Any]]], Any]:
    """Guard and decorator factory requiring an authenticated user with an allowed role."""
    allowed_roles = set(roles)

    def check(request: Request) -> Optional[Response]:
        if not _is_request_authenticated(request):
            raise Unauthorized("Authentication required.")

        current_role = _resolve_claim(request, "role", session_key)
        if current_role not in allowed_roles:
            raise Forbidden("Insufficient role permissions.")
        return None

    def guard_or_decorator(target: Union[Request, Callable[..., Any]]) -> Any:
        return _dual_guard(check, target)

    return guard_or_decorator


def require_permissions(
    *perms: str, session_key: str = "permissions"
) -> Callable[[Union[Request, Callable[..., Any]]], Any]:
    """Guard and decorator factory requiring an authenticated user with all specified permissions."""
    required = set(perms)

    def check(request: Request) -> Optional[Response]:
        if not _is_request_authenticated(request):
            raise Unauthorized("Authentication required.")

        granted = _resolve_claim(request, "permissions", session_key) or []
        if not required.issubset(set(granted)):
            raise Forbidden("Missing required permissions.")
        return None

    def guard_or_decorator(target: Union[Request, Callable[..., Any]]) -> Any:
        return _dual_guard(check, target)

    return guard_or_decorator


def require_api_key(
    keys: Optional[Union[str, Iterable[str], Request, Callable[..., Any]]] = None,
    header_name: str = "X-API-Key",
    setting_name: str = "API_KEYS",
) -> Any:
    """Guard and decorator factory verifying an API key header in constant time."""
    is_bare_target = isinstance(keys, Request) or callable(keys)
    configured_keys = None if is_bare_target else keys

    def check(request: Request) -> Optional[Response]:
        provided = request.headers.get(header_name, "")
        if configured_keys is not None:
            allowed: List[str] = (
                [configured_keys]
                if isinstance(configured_keys, str)
                else list(configured_keys)
            )
        else:
            allowed = list(getattr(settings, setting_name, []))

        if not provided or not allowed:
            raise Unauthorized("Invalid or missing API key.")

        if not any(hmac.compare_digest(provided, valid_key) for valid_key in allowed):
            raise Unauthorized("Invalid or missing API key.")
        return None

    if is_bare_target:
        return _dual_guard(check, keys)

    def guard_or_decorator(target: Union[Request, Callable[..., Any]]) -> Any:
        return _dual_guard(check, target)

    return guard_or_decorator


def require_https(target: Union[Request, Callable[..., Any]]) -> Any:
    """Guard and decorator enforcing encrypted HTTPS transport."""

    def check(request: Request) -> Optional[Response]:
        forwarded_proto = request.headers.get("X-Forwarded-Proto", "").lower()
        if request.scheme.lower() != "https" and forwarded_proto != "https":
            raise Forbidden("HTTPS connection required.")
        return None

    return _dual_guard(check, target)
