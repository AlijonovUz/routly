from typing import Any
from webob.response import Response as BaseResponse


class Response(BaseResponse):
    """Represents an outgoing HTTP response, extending WebOb's Response."""

    pass


def build_response(result: Any) -> Response:
    """Converts a route handler's return value into a standard Routly Response object.

    Handles:
        - Response instances: returned as-is
        - (body, status_code) tuples: unpacks status code and serializes body
        - dict / list: serialized as application/json
        - str: text/html if markup detected, text/plain otherwise
        - None: empty 200 OK response
    """
    if isinstance(result, BaseResponse):
        return result

    response = Response()

    if isinstance(result, tuple):
        body, status_code = result
        response.status_code = status_code
        result = body

    if isinstance(result, (dict, list)):
        response.json = result
        response.content_type = "application/json"

    elif isinstance(result, str):
        response.text = result

        if (
            "<html" in result.lower()
            or "<head" in result.lower()
            or "<body" in result.lower()
        ):
            response.content_type = "text/html"
        else:
            response.content_type = "text/plain"

    elif result is None:
        pass

    return response


def redirect(location: str, status_code: int = 302) -> Response:
    """Creates an HTTP redirect response to the specified URL location."""
    response = Response()
    response.status_code = status_code
    response.location = location
    return response
