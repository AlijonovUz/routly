from http.cookies import SimpleCookie
import json as json_lib
import mimetypes
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlencode
import uuid
from webob import Request as WebObRequest

from routly.http import Response

REDIRECT_STATUSES: Set[int] = {301, 302, 303, 307, 308}


class TestClient:
    """In-process WSGI test client with persistent cookies, redirects, and lifecycle support."""

    __test__ = False

    def __init__(
        self,
        app: Any,
        base_url: str = "http://localhost",
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        """Initializes the test client wrapping a Routly or WSGI application."""
        self.app: Any = app
        self.base_url: str = base_url.rstrip("/")
        self.headers: Dict[str, str] = dict(headers or {})
        self.cookies: Dict[str, str] = {}

    def __enter__(self) -> "TestClient":
        """Executes application startup hooks when entering a context manager block."""
        if hasattr(self.app, "startup"):
            self.app.startup()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Executes application shutdown hooks when exiting a context manager block."""
        if hasattr(self.app, "shutdown"):
            self.app.shutdown()

    def clear_cookies(self) -> None:
        """Clears all cookies currently stored in the client cookie jar."""
        self.cookies.clear()

    def _build_url(self, path: str, params: Optional[Dict[str, Any]] = None) -> str:
        """Appends URL-encoded query parameters to the request path."""
        if not params:
            return path
        separator = "&" if "?" in path else "?"
        return f"{path}{separator}{urlencode(params, doseq=True)}"

    def _encode_multipart(
        self,
        data: Any = None,
        files: Any = None,
    ) -> Tuple[bytes, str]:
        """Encodes form fields and uploaded files as a multipart/form-data body."""
        boundary = f"----RoutlyBoundary{uuid.uuid4().hex}"
        chunks: List[bytes] = []

        data_items = list(data.items()) if isinstance(data, dict) else list(data or [])
        for field_name, val in data_items:
            values = val if isinstance(val, (list, tuple)) else [val]
            for item in values:
                safe_field = str(field_name).replace('"', "")
                chunks.append(f"--{boundary}\r\n".encode("ascii"))
                chunks.append(
                    f'Content-Disposition: form-data; name="{safe_field}"\r\n\r\n'.encode(
                        "utf-8"
                    )
                )
                chunks.append(str(item).encode("utf-8"))
                chunks.append(b"\r\n")

        file_items = (
            list(files.items()) if isinstance(files, dict) else list(files or [])
        )
        for field_name, spec in file_items:
            if isinstance(spec, tuple):
                if len(spec) == 2:
                    filename, raw_content = spec
                    ctype = (
                        mimetypes.guess_type(filename)[0] or "application/octet-stream"
                    )
                elif len(spec) == 3:
                    filename, raw_content, ctype = spec
                else:
                    raise ValueError(
                        "File tuple must be (filename, content[, content_type])"
                    )
            else:
                filename = str(field_name)
                raw_content = spec
                ctype = "application/octet-stream"

            if hasattr(raw_content, "read"):
                raw_content = raw_content.read()
            if isinstance(raw_content, str):
                file_bytes = raw_content.encode("utf-8")
            elif isinstance(raw_content, bytes):
                file_bytes = raw_content
            else:
                raise TypeError(
                    f"Unsupported file content type: {type(raw_content).__name__}"
                )

            safe_field = (
                str(field_name).replace('"', "").replace("\r", "").replace("\n", "")
            )
            safe_filename = (
                str(filename).replace('"', "").replace("\r", "").replace("\n", "")
            )
            chunks.append(f"--{boundary}\r\n".encode("ascii"))
            chunks.append(
                f'Content-Disposition: form-data; name="{safe_field}"; filename="{safe_filename}"\r\n'.encode(
                    "utf-8"
                )
            )
            chunks.append(f"Content-Type: {ctype}\r\n\r\n".encode("utf-8"))
            chunks.append(file_bytes)
            chunks.append(b"\r\n")

        chunks.append(f"--{boundary}--\r\n".encode("ascii"))
        return b"".join(chunks), f"multipart/form-data; boundary={boundary}"

    def _prepare_payload(
        self,
        json: Any = None,
        data: Any = None,
        body: Any = None,
        files: Any = None,
        content_type: Optional[str] = None,
    ) -> Tuple[Optional[bytes], Optional[str]]:
        """Serializes JSON, multipart files, form data, or raw body into bytes."""
        if files is not None:
            multipart_body, multipart_ct = self._encode_multipart(
                data=data, files=files
            )
            return multipart_body, content_type or multipart_ct

        if json is not None:
            return (
                json_lib.dumps(json).encode("utf-8"),
                content_type or "application/json",
            )

        payload: Any = data if data is not None else body
        if payload is None:
            return None, content_type

        if isinstance(payload, dict) and data is not None:
            return (
                urlencode(payload, doseq=True).encode("utf-8"),
                content_type or "application/x-www-form-urlencoded",
            )
        if isinstance(payload, (dict, list)):
            return (
                json_lib.dumps(payload).encode("utf-8"),
                content_type or "application/json",
            )
        if isinstance(payload, str):
            return payload.encode("utf-8"), content_type or "text/plain"
        if isinstance(payload, bytes):
            return payload, content_type or "application/octet-stream"

        raise TypeError(f"Unsupported request payload type: {type(payload).__name__}")

    def _build_headers(
        self,
        headers: Optional[Dict[str, str]],
        cookies: Optional[Dict[str, str]],
    ) -> Dict[str, str]:
        """Merges client defaults, per-request headers, and cookie jar values."""
        merged = dict(self.headers)
        if headers:
            merged.update(headers)

        active_cookies = dict(self.cookies)
        if cookies:
            active_cookies.update(cookies)

        if active_cookies and not any(k.lower() == "cookie" for k in merged):
            merged["Cookie"] = "; ".join(
                f"{key}={val}" for key, val in active_cookies.items()
            )

        return merged

    def _update_cookies(self, response: Response) -> None:
        """Updates or removes cookies in the cookie jar from Set-Cookie response headers."""
        set_cookie_headers = response.headers.getall("Set-Cookie")
        if not set_cookie_headers:
            return

        jar = SimpleCookie()
        for header_val in set_cookie_headers:
            jar.load(header_val)

        for name, morsel in jar.items():
            max_age = morsel["max-age"]
            expires = morsel["expires"]
            is_deleted = max_age == "0" or (
                morsel.value == "" and bool(expires) and "1970" in expires
            )
            if is_deleted:
                self.cookies.pop(name, None)
            else:
                self.cookies[name] = morsel.value

    def request(
        self,
        path: str,
        method: str = "GET",
        params: Optional[Dict[str, Any]] = None,
        json: Any = None,
        data: Any = None,
        body: Any = None,
        files: Any = None,
        headers: Optional[Dict[str, str]] = None,
        cookies: Optional[Dict[str, str]] = None,
        content_type: Optional[str] = None,
        follow_redirects: bool = False,
        max_redirects: int = 10,
    ) -> Response:
        """Executes an in-process HTTP request against the wrapped WSGI application."""
        current_url = self._build_url(path, params)
        current_method = method.upper()
        payload_bytes, resolved_ct = self._prepare_payload(
            json=json, data=data, body=body, files=files, content_type=content_type
        )

        for _ in range(max_redirects + 1):
            req_kwargs: Dict[str, Any] = {
                "method": current_method,
                "base_url": self.base_url,
                "headers": self._build_headers(headers, cookies),
            }
            if payload_bytes is not None:
                req_kwargs["body"] = payload_bytes
                if resolved_ct:
                    req_kwargs["content_type"] = resolved_ct

            req = WebObRequest.blank(current_url, **req_kwargs)
            res = req.get_response(self.app)
            self._update_cookies(res)

            if not follow_redirects or res.status_code not in REDIRECT_STATUSES:
                return res

            location = res.location
            if not location:
                return res

            current_url = location
            if res.status_code in {301, 302, 303}:
                current_method = "GET"
                payload_bytes = None
                resolved_ct = None

        raise RuntimeError(f"Exceeded maximum redirects ({max_redirects})")

    def get(self, path: str, **kwargs: Any) -> Response:
        """Sends an HTTP GET request."""
        return self.request(path, method="GET", **kwargs)

    def post(self, path: str, body: Any = None, **kwargs: Any) -> Response:
        """Sends an HTTP POST request."""
        return self.request(path, method="POST", body=body, **kwargs)

    def put(self, path: str, body: Any = None, **kwargs: Any) -> Response:
        """Sends an HTTP PUT request."""
        return self.request(path, method="PUT", body=body, **kwargs)

    def patch(self, path: str, body: Any = None, **kwargs: Any) -> Response:
        """Sends an HTTP PATCH request."""
        return self.request(path, method="PATCH", body=body, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> Response:
        """Sends an HTTP DELETE request."""
        return self.request(path, method="DELETE", **kwargs)

    def options(self, path: str, **kwargs: Any) -> Response:
        """Sends an HTTP OPTIONS request."""
        return self.request(path, method="OPTIONS", **kwargs)

    def head(self, path: str, **kwargs: Any) -> Response:
        """Sends an HTTP HEAD request."""
        return self.request(path, method="HEAD", **kwargs)
