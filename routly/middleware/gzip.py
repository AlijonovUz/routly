import gzip
from routly.conf import settings
from routly.http import Request, Response
from routly.middleware.base import BaseMiddleware


class GZipMiddleware(BaseMiddleware):
    """Compresses outgoing response bodies using GZip if supported by the client."""

    @property
    def min_length(self) -> int:
        """Minimum body size in bytes before compression is applied."""
        return getattr(settings, "GZIP_MIN_LENGTH", 200)

    @property
    def compress_level(self) -> int:
        """GZip compression level (1-9)."""
        return getattr(settings, "GZIP_COMPRESS_LEVEL", 6)

    def process_response(self, request: Request, response: Response) -> Response:
        """Compresses response body and updates Content-Encoding and Content-Length headers."""
        accept_encoding: str = request.headers.get("Accept-Encoding", "").lower()
        if "gzip" not in accept_encoding:
            return response

        if "Content-Encoding" in response.headers:
            return response

        if (
            request.method.upper() == "HEAD"
            or response.status_code in (204, 304)
            or getattr(response, "is_streaming", False)
        ):
            return response

        body: bytes = response.body
        if len(body) < self.min_length:
            return response

        compressed_body: bytes = gzip.compress(body, compresslevel=self.compress_level)
        if len(compressed_body) >= len(body):
            return response

        response.body = compressed_body
        response.headers["Content-Encoding"] = "gzip"
        response.headers["Content-Length"] = str(len(compressed_body))

        if "Vary" in response.headers:
            if "Accept-Encoding" not in response.headers["Vary"]:
                response.headers["Vary"] += ", Accept-Encoding"
        else:
            response.headers["Vary"] = "Accept-Encoding"

        return response
