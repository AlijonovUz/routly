import re
import uuid
from typing import Any, Callable, Dict, Optional, Pattern, Tuple, List, Iterable

PARAM_PATTERN: Pattern[str] = re.compile(
    r"\{([a-zA-Z_][a-zA-Z0-9_]*)(?::([a-zA-Z_][a-zA-Z0-9_]*))?\}"
)

CONVERTERS: Dict[str, Tuple[str, Callable[[str], Any]]] = {
    "str": (r"[^/]+", str),
    "int": (r"[0-9]+", int),
    "float": (r"[0-9]+(?:\.[0-9]+)?", float),
    "slug": (r"[a-zA-Z0-9_-]+", str),
    "uuid": (
        r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}",
        uuid.UUID,
    ),
    "path": (r".+", str),
}


def _compile_path(path: str) -> Tuple[Pattern[str], Dict[str, Callable[[str], Any]]]:
    """Compiles a URL pattern with typed converters into a regex and converter map."""
    regex_parts = ["^"]
    converters: Dict[str, Callable[[str], Any]] = {}
    cursor = 0

    for match in PARAM_PATTERN.finditer(path):
        regex_parts.append(re.escape(path[cursor : match.start()]))
        param_name = match.group(1)
        converter_name = match.group(2) or "str"

        if converter_name not in CONVERTERS:
            raise ValueError(f"Unknown converter '{converter_name}' in route '{path}'")

        pattern_str, converter_fn = CONVERTERS[converter_name]
        regex_parts.append(f"(?P<{param_name}>{pattern_str})")
        converters[param_name] = converter_fn
        cursor = match.end()

    regex_parts.append(re.escape(path[cursor:]) + "$")
    return re.compile("".join(regex_parts)), converters


class Route:
    """Represents an HTTP route mapping a URL pattern to a handler function."""

    def __init__(
        self,
        path: str,
        handler: Callable[..., Any],
        method: str = "GET",
        dependencies: Optional[Iterable[Callable[..., Any]]] = None,
    ) -> None:
        """Initializes a route with a URL path pattern, handler, and HTTP method."""
        self.path: str = path
        self.handler: Callable[..., Any] = handler
        self.method: str = method.upper()
        self.dependencies: List[Callable[..., Any]] = list(dependencies or [])
        self._regex, self._converters = _compile_path(path)

    def match_path(self, request_path: str) -> Optional[Dict[str, Any]]:
        """Matches a request URL path against the route pattern and converts extracted parameters."""
        match = self._regex.match(request_path)
        if match is None:
            return None

        return {
            name: self._converters[name](value)
            for name, value in match.groupdict().items()
        }

    def match(self, request_path: str, request_method: str) -> Optional[Dict[str, Any]]:
        """Matches both the HTTP method and the URL path against this route."""
        if self.method != request_method.upper():
            return None

        return self.match_path(request_path)
