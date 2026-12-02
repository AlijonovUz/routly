import contextvars
import os
from pathlib import Path
from typing import Any, BinaryIO, Dict, List, Optional
from webob import Request as BaseRequest

current_request: contextvars.ContextVar[Optional["Request"]] = contextvars.ContextVar(
    "current_request", default=None
)
_MISSING: Any = object()


def _is_file_field(value: Any) -> bool:
    """Returns True if a form value represents a multipart uploaded file object."""
    return hasattr(value, "file") and bool(getattr(value, "filename", None))


class UploadedFile:
    """Represents a file uploaded via a multipart/form-data HTTP request."""

    def __init__(self, field_storage: Any) -> None:
        """Wraps an incoming multipart FieldStorage object with safe file helpers."""
        raw_name = getattr(field_storage, "filename", None) or "upload"
        normalized = raw_name.replace("\\", "/")
        safe_name = (
            Path(normalized).name.replace('"', "").replace("\r", "").replace("\n", "")
        )
        self.filename: str = safe_name or "upload"
        self.content_type: str = (
            getattr(field_storage, "type", None) or "application/octet-stream"
        )
        self.file: BinaryIO = field_storage.file

    @property
    def size(self) -> int:
        """Returns the uploaded file size in bytes without moving the read cursor."""
        pos = self.file.tell()
        self.file.seek(0, os.SEEK_END)
        total = self.file.tell()
        self.file.seek(pos)
        return total

    def read(self, size: int = -1) -> bytes:
        """Reads bytes from the uploaded file stream."""
        return self.file.read(size)

    def seek(self, offset: int, whence: int = os.SEEK_SET) -> int:
        """Moves the underlying file stream cursor."""
        return self.file.seek(offset, whence)

    def save(self, destination: str | Path, chunk_size: int = 65536) -> Path:
        """Streams the uploaded file safely to a target directory or file path."""
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")

        dest_path = Path(destination)
        if dest_path.is_dir() or str(destination).endswith(("/", "\\")):
            target_path = dest_path / self.filename
        else:
            target_path = dest_path

        target_path.parent.mkdir(parents=True, exist_ok=True)
        pos = self.file.tell()
        self.file.seek(0)
        try:
            with target_path.open("wb") as out_file:
                while chunk := self.file.read(chunk_size):
                    out_file.write(chunk)
        finally:
            self.file.seek(pos)

        return target_path


class Request(BaseRequest):
    """Represents an incoming HTTP request, extending WebOb's Request with Routly features."""

    def _collect_uploaded_files(self) -> List[tuple[str, UploadedFile]]:
        """Extracts uploaded files from multipart form submissions."""
        cached: Optional[List[tuple[str, UploadedFile]]] = getattr(
            self, "_uploaded_files_cache", None
        )
        if cached is not None:
            return cached

        if "multipart/form-data" not in (self.content_type or "").lower():
            return []

        collected = [
            (key, UploadedFile(value))
            for key, value in self.POST.items()
            if _is_file_field(value)
        ]
        self._uploaded_files_cache = collected
        return collected

    @property
    def files(self) -> Dict[str, UploadedFile]:
        """Returns a mapping of uploaded file field names to UploadedFile instances."""
        return {name: uploaded for name, uploaded in self._collect_uploaded_files()}

    def get_files(self, name: str) -> List[UploadedFile]:
        """Returns all uploaded files submitted under the specified form field name."""
        return [
            uploaded
            for field_name, uploaded in self._collect_uploaded_files()
            if field_name == name
        ]

    def get_json(self, default: Any = _MISSING, silent: bool = False) -> Any:
        """Parses the JSON request body cleanly, raising BadRequest on invalid payloads."""
        if not self.body:
            if default is not _MISSING:
                return default
            if silent:
                return None
            from routly.exceptions import BadRequest

            raise BadRequest("JSON request body is required.")

        try:
            return self.json
        except ValueError as exc:
            if silent:
                return None if default is _MISSING else default
            from routly.exceptions import BadRequest

            raise BadRequest("Invalid JSON payload.", exc=exc)
