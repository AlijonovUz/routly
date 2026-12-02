"""Command implementations for the Routly CLI."""

import code
import importlib
import importlib.util
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional, Set
from wsgiref.simple_server import WSGIRequestHandler, make_server

from routly.conf import settings
from routly.middleware.logging import LoggingMiddleware

from routly.cli.templates import (
    GITIGNORE_TEMPLATE,
    INDEX_HTML_TEMPLATE,
    MAIN_TEMPLATE,
    SETTINGS_TEMPLATE,
    STYLES_CSS_TEMPLATE,
)

IGNORED_DIRS: Set[str] = {
    ".git",
    ".idea",
    ".pytest_cache",
    ".venv",
    "__pycache__",
    "node_modules",
    "venv",
}
WATCHED_EXTENSIONS: Set[str] = {".py", ".html", ".css"}


def _load_app(target: str) -> Any:
    """Imports and returns a WSGI application from a 'module:attribute' string."""
    if ":" not in target:
        raise ValueError(f"Invalid app target '{target}'. Expected 'module:app'.")

    module_name, attr_name = target.split(":", 1)
    cwd = os.getcwd()
    if cwd not in sys.path:
        sys.path.insert(0, cwd)

    if "ROUTLY_SETTINGS_MODULE" not in os.environ and "." in module_name:
        package_name = module_name.rsplit(".", 1)[0]
        candidate_settings = f"{package_name}.settings"
        if importlib.util.find_spec(candidate_settings) is not None:
            os.environ["ROUTLY_SETTINGS_MODULE"] = candidate_settings

    settings._setup()
    module = importlib.import_module(module_name)
    return getattr(module, attr_name)


def _iter_watched_files(root: Path) -> Dict[Path, float]:
    """Collects modification timestamps for watched source and template files."""
    snapshots: Dict[Path, float] = {}

    for current_dir, dirnames, filenames in os.walk(root):
        dirnames[:] = [dirname for dirname in dirnames if dirname not in IGNORED_DIRS]
        for filename in filenames:
            path = Path(current_dir) / filename
            if path.suffix not in WATCHED_EXTENSIONS:
                continue

            try:
                snapshots[path] = path.stat().st_mtime
            except OSError:
                continue

    return snapshots


class _QuietWSGIHandler(WSGIRequestHandler):
    """Suppresses default wsgiref access logs when LoggingMiddleware is active."""

    def log_message(self, format: str, *args: Any) -> None:
        """No-op override to avoid duplicate access logging."""
        return None


def _serve_once(app_target: str, host: str, port: int) -> int:
    """Starts the built-in WSGI development server for a single process."""
    try:
        app = _load_app(app_target)
    except (ValueError, ImportError, AttributeError) as exc:
        print(f"Error loading '{app_target}': {exc}", file=sys.stderr)
        return 1

    if hasattr(app, "startup"):
        app.startup()

    middlewares = getattr(getattr(app, "middleware", None), "middlewares", [])
    has_logging = any(isinstance(mw, LoggingMiddleware) for mw in middlewares)
    server_kwargs: Dict[str, Any] = (
        {"handler_class": _QuietWSGIHandler} if has_logging else {}
    )

    print(f"Routly development server running at http://{host}:{port} (Ctrl+C to quit)")
    try:
        with make_server(host, port, app, **server_kwargs) as server:
            server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        if hasattr(app, "shutdown"):
            app.shutdown()

    return 0


def cmd_secretkey() -> int:
    """Generates and prints a cryptographically secure SECRET_KEY."""
    print(secrets.token_urlsafe(50))
    return 0


def cmd_create(project_name: str = ".", target_dir: Optional[Path] = None) -> int:
    """Scaffolds a new Routly project directory with starter files."""
    base_dir = target_dir or Path.cwd()

    if project_name == ".":
        project_dir = base_dir
        display_name = base_dir.name
        if (project_dir / "main.py").exists() or (project_dir / "settings.py").exists():
            print(
                "Error: 'main.py' or 'settings.py' already exists here.",
                file=sys.stderr,
            )
            return 1
    else:
        if (
            not project_name
            or "/" in project_name
            or "\\" in project_name
            or project_name == ".."
        ):
            print("Error: Invalid project name.", file=sys.stderr)
            return 1

        project_dir = base_dir / project_name
        display_name = project_name
        if project_dir.exists():
            print(f"Error: Directory '{project_name}' already exists.", file=sys.stderr)
            return 1

    (project_dir / "templates").mkdir(parents=True, exist_ok=True)
    (project_dir / "static" / "css").mkdir(parents=True, exist_ok=True)

    secret_key = secrets.token_urlsafe(50)
    (project_dir / "main.py").write_text(
        MAIN_TEMPLATE.format(project_name=display_name), encoding="utf-8"
    )
    (project_dir / "settings.py").write_text(
        SETTINGS_TEMPLATE.format(project_name=display_name, secret_key=secret_key),
        encoding="utf-8",
    )
    (project_dir / "templates" / "index.html").write_text(
        INDEX_HTML_TEMPLATE, encoding="utf-8"
    )
    (project_dir / "static" / "css" / "styles.css").write_text(
        STYLES_CSS_TEMPLATE.lstrip(), encoding="utf-8"
    )
    (project_dir / ".gitignore").write_text(GITIGNORE_TEMPLATE, encoding="utf-8")

    print(f"Created Routly project '{display_name}' at {project_dir}")
    print("\nNext steps:")
    if project_name != ".":
        print(f"  cd {project_name}")
    print("  routly runserver")
    return 0


def cmd_routes(app_target: str) -> int:
    """Displays a formatted table of all routes registered on the application."""
    try:
        app = _load_app(app_target)
    except (ValueError, ImportError, AttributeError) as exc:
        print(f"Error loading '{app_target}': {exc}", file=sys.stderr)
        return 1

    routes = getattr(app, "routes", None)
    if routes is None:
        print(
            f"Error: '{app_target}' does not expose a 'routes' attribute.",
            file=sys.stderr,
        )
        return 1

    if not routes:
        print("No routes registered.")
        return 0

    method_width = max(len("METHOD"), *(len(r.method) for r in routes))
    path_width = max(len("PATH"), *(len(r.path) for r in routes))

    print(f"{'METHOD':<{method_width}}  {'PATH':<{path_width}}  HANDLER")
    print(f"{'-' * method_width}  {'-' * path_width}  {'-' * 24}")
    for route in routes:
        handler_name = getattr(route.handler, "__name__", type(route.handler).__name__)
        module_name = getattr(route.handler, "__module__", "unknown")
        print(
            f"{route.method:<{method_width}}  {route.path:<{path_width}}  {module_name}.{handler_name}"
        )

    return 0


def cmd_runserver(
    app_target: str,
    host: str = "127.0.0.1",
    port: int = 8000,
    reload: bool = False,
) -> int:
    """Runs the WSGI development server, optionally watching files for changes."""
    if not reload or os.environ.get("ROUTLY_RELOADER_CHILD") == "1":
        return _serve_once(app_target, host, port)

    print("Watching for file changes with StatReloader...")
    env = os.environ.copy()
    env["ROUTLY_RELOADER_CHILD"] = "1"
    cmd = [
        sys.executable,
        "-m",
        "routly",
        "runserver",
        app_target,
        "--host",
        host,
        "--port",
        str(port),
    ]

    snapshot = _iter_watched_files(Path.cwd())
    process = subprocess.Popen(cmd, env=env)

    try:
        while True:
            time.sleep(0.8)
            current = _iter_watched_files(Path.cwd())
            if current != snapshot:
                print("\nDetected file change, reloading server...")
                snapshot = current
                process.terminate()
                process.wait()
                process = subprocess.Popen(cmd, env=env)
    except KeyboardInterrupt:
        process.terminate()
        process.wait()
        print("\nServer stopped.")

    return 0


def cmd_shell(app_target: str = "main:app") -> int:
    """Starts an interactive Python shell with the Routly application preloaded."""
    try:
        app = _load_app(app_target)
    except (ValueError, ImportError, AttributeError) as exc:
        print(f"Error loading '{app_target}': {exc}", file=sys.stderr)
        return 1

    from routly import __version__
    from routly.http import Request
    from routly.testing import TestClient

    if hasattr(app, "startup"):
        app.startup()

    namespace: Dict[str, Any] = {
        "app": app,
        "settings": settings,
        "Request": Request,
        "TestClient": TestClient,
    }

    banner = (
        f"Routly {__version__} interactive shell (Python {sys.version.split()[0]})\n"
        f"Loaded '{app_target}' -> app, settings, Request, TestClient"
    )

    try:
        code.interact(banner=banner, local=namespace, exitmsg="")
    finally:
        if hasattr(app, "shutdown"):
            app.shutdown()

    return 0
