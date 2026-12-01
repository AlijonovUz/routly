from typing import Dict, NoReturn, Optional, Type


class HttpException(Exception):
    """Base class for all Routly HTTP exceptions."""

    status_code: int = 500
    default_message: str = "Internal Server Error"
    default_title: str = "Server Error"

    def __init__(
        self,
        message: Optional[str] = None,
        title: Optional[str] = None,
        exc: Optional[Exception] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        """Initializes the HTTP exception with optional message, title, cause, and headers."""
        self.message: str = message or self.default_message
        self.title: str = title or self.default_title
        self.exc: Optional[Exception] = exc
        self.headers: Dict[str, str] = headers or {}

        super().__init__(self.message)


class BadRequest(HttpException):
    """400 Bad Request exception."""

    status_code: int = 400
    default_message: str = "Bad Request"
    default_title: str = "Bad Request"


class Unauthorized(HttpException):
    """401 Unauthorized exception."""

    status_code: int = 401
    default_message: str = "Unauthorized"
    default_title: str = "Authentication Required"


class Forbidden(HttpException):
    """403 Forbidden exception."""

    status_code: int = 403
    default_message: str = "Forbidden"
    default_title: str = "Access Forbidden"


class NotFound(HttpException):
    """404 Not Found exception."""

    status_code: int = 404
    default_message: str = "Not Found"
    default_title: str = "Page Not Found"


class MethodNotAllowed(HttpException):
    """405 Method Not Allowed exception."""

    status_code: int = 405
    default_message: str = "Method Not Allowed"
    default_title: str = "HTTP Method Not Allowed"


class UnprocessableEntity(HttpException):
    """422 Unprocessable Entity exception."""

    status_code: int = 422
    default_message: str = "Unprocessable Entity"
    default_title: str = "Validation Error"


class TooManyRequests(HttpException):
    """429 Too Many Requests exception."""

    status_code: int = 429
    default_message: str = "Too Many Requests"
    default_title: str = "Rate Limit Exceeded"


class InternalServerError(HttpException):
    """500 Internal Server Error exception."""

    status_code: int = 500
    default_message: str = "Internal Server Error"
    default_title: str = "Internal Server Error"


STATUS_MAP: Dict[int, Type[HttpException]] = {
    400: BadRequest,
    401: Unauthorized,
    403: Forbidden,
    404: NotFound,
    405: MethodNotAllowed,
    422: UnprocessableEntity,
    429: TooManyRequests,
    500: InternalServerError,
}


def abort(code: int, message: Optional[str] = None) -> NoReturn:
    """Raises an appropriate HttpException corresponding to the given HTTP status code."""
    exc_class = STATUS_MAP.get(code, HttpException)
    raise exc_class(message)
