import contextvars
from typing import Optional
from webob import Request as BaseRequest

current_request: contextvars.ContextVar[Optional["Request"]] = contextvars.ContextVar(
    "current_request", default=None
)


class Request(BaseRequest):
    """Represents an incoming HTTP request, extending WebOb's Request with Routly features."""

    pass
