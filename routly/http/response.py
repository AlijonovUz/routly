from collections.abc import Iterable, Iterator
from datetime import date, datetime, time
from decimal import Decimal
from enum import Enum
import json
import mimetypes
from pathlib import Path
from typing import Any
import uuid
from webob.response import Response as BaseResponse


class Response(BaseResponse):
    """Represents an outgoing HTTP response, extending WebOb's Response."""

    pass


def _json_default(obj: Any) -> Any:
    """Serializes common Python standard-library objects into JSON-safe values."""
    if isinstance(obj, uuid.UUID):
        return str(obj)
    if isinstance(obj, (datetime, date, time)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, Path):
        return str(obj)
    if isinstance(obj, (set, frozenset)):
        return list(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def build_response(result: Any) -> Response:
    """Converts a route handler's return value into a standard Routly Response object.

    Handles:
        - Response instances: returned as-is
        - (body, status_code) or (body, status_code, headers) tuples
        - dict / list: serialized as application/json
        - str: text/html if markup detected, text/plain otherwise
        - None: empty 200 OK response
    """
    if isinstance(result, BaseResponse):
        return result

    response = Response()
    extra_headers: dict[str, str] | None = None

    if isinstance(result, tuple):
        if len(result) == 2:
            body, status_code = result
        elif len(result) == 3:
            body, status_code, extra_headers = result
        else:
            raise ValueError(
                "Response tuple must be (body, status_code) or (body, status_code, headers)"
            )
        response.status_code = status_code
        result = body

    if isinstance(result, (dict, list)):
        response.text = json.dumps(result, default=_json_default)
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

    if extra_headers:
        response.headers.update(extra_headers)

    return response


def redirect(location: str, status_code: int = 302) -> Response:
    """Creates an HTTP redirect response to the specified URL location."""
    response = Response()
    response.status_code = status_code
    response.location = location
    return response


def _iter_bytes(content: Iterable[bytes | str]) -> Iterator[bytes]:
    """Yields byte chunks from an iterable of bytes or strings."""
    for chunk in content:
        if isinstance(chunk, str):
            yield chunk.encode("UTF-8")
        else:
            yield chunk


def _iter_file(path: Path, chunk_size: int) -> Iterator[bytes]:
    """Reads and yields chunks from a file lazily until EOF."""
    with path.open("rb") as file_obj:
        while chunk := file_obj.read(chunk_size):
            yield chunk


def _safe_filename(name: str) -> str:
    """Sanitizes a filename for safe use in Content-Disposition headers."""
    cleaned = Path(name).name.replace('"', "").replace("\r", "").replace("\n", "")
    return cleaned or "download"


class StreamingResponse(Response):
    """Streams response chunks iteratively without buffering the full body in memory."""

    is_streaming: bool = True

    def __init__(
        self,
        content: Iterable[bytes | str],
        status_code: int = 200,
        content_type: str = "application/octet-stream",
        headers: dict[str, str] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            status=status_code,
            app_iter=_iter_bytes(content),
            content_type=content_type,
            **kwargs,
        )

        if headers:
            self.headers.update(headers)


class FileResponse(StreamingResponse):
    """Streams a file from disk in fixed-size chunks with MIME type detection."""

    def __init__(
        self,
        path: str | Path,
        status_code: int = 200,
        content_type: str | None = None,
        filename: str | None = None,
        as_attachment: bool = False,
        chunk_size: int = 65536,
        headers: dict[str, str] | None = None,
    ) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")

        file_path = Path(path)
        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")

        guessed_type, _ = mimetypes.guess_type(str(file_path))
        resolved_type = content_type or guessed_type or "application/octet-stream"

        response_headers = dict(headers) if headers else {}
        has_disposition = any(
            key.lower() == "content-disposition" for key in response_headers
        )

        if not has_disposition and (as_attachment or filename is not None):
            disposition = "attachment" if as_attachment else "inline"
            safe_name = _safe_filename(filename or file_path.name)
            response_headers["Content-Disposition"] = (
                f'{disposition}; filename="{safe_name}"'
            )

        super().__init__(
            content=_iter_file(file_path, chunk_size),
            status_code=status_code,
            content_type=resolved_type,
            headers=response_headers,
            content_length=file_path.stat().st_size,
        )
