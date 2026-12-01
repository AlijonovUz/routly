"""
Routly Example Application.

Showcases the key capabilities of the Routly microframework:
- Dynamic URL routing and method decorators (@app.get, @app.post, etc.)
- Jinja2 template rendering with CSRF protection and static helpers
- Secure Authentication (PBKDF2 password hashing, HMAC-SHA256 sessions)
- REST API CRUD with JSON content negotiation and custom HTTP exceptions
- Interactive Tailwind CSS debugger on unhandled exceptions
"""

import hashlib
import hmac
from pathlib import Path
import secrets
from typing import Any, Dict, List, Optional, Tuple, Union

from routly import Request, Response, RoutlyApp, UploadedFile, redirect
from routly.conf import settings
from routly.exceptions import BadRequest, NotFound

app = RoutlyApp()

USERS: Dict[int, Dict[str, Any]] = {}

ITEMS: Dict[int, Dict[str, Any]] = {
    1: {"id": 1, "title": "Routly o'rganish", "done": True},
    2: {"id": 2, "title": "REST API sinash", "done": False},
}


# ==============================================================================
# Security & Password Utilities
# ==============================================================================


def hash_password(password: str) -> str:
    """Hashes a password using PBKDF2-HMAC-SHA256 with a unique random salt."""
    salt: str = secrets.token_hex(16)
    key: bytes = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000
    )
    return f"{salt}${key.hex()}"


def verify_password(password: str, hashed: str) -> bool:
    """Verifies a plain password against a stored PBKDF2 salt$hash string."""
    if "$" not in hashed:
        return False
    salt, key_hex = hashed.split("$", 1)
    new_key: bytes = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000
    )
    return hmac.compare_digest(new_key.hex(), key_hex)


# ==============================================================================
# Web Views & Templating
# ==============================================================================


@app.get("/")
def index(request: Request) -> str:
    """Renders the main developer showcase and quickstart dashboard."""
    return app.template("index.html")


@app.get("/hello/{name}")
def greet(request: Request, name: str) -> str:
    """Demonstrates dynamic URL path parameter extraction."""
    return f"Salom, {name}!"


@app.post("/add-item")
def add_item_form(request: Request) -> str:
    """Handles HTML form submission with CSRF token verification."""
    title: str = request.POST.get("title", "Nomsiz")
    new_id: int = max(ITEMS.keys(), default=0) + 1
    ITEMS[new_id] = {"id": new_id, "title": title, "done": False}
    return app.template("index.html")


# ==============================================================================
# Authentication & Session Management
# ==============================================================================


ALLOWED_AVATAR_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}


def save_user_avatar(avatar: UploadedFile) -> str:
    """Validates and saves an uploaded avatar file under MEDIA_ROOT, returning its relative path."""
    suffix = Path(avatar.filename).suffix.lower()
    if suffix not in ALLOWED_AVATAR_EXTENSIONS:
        raise ValueError(
            "Faqat rasm fayllari (PNG, JPG, GIF, WEBP, SVG) yuklanishi mumkin."
        )

    media_root = Path(
        getattr(settings, "MEDIA_ROOT", None)
        or Path(__file__).resolve().parent / "media"
    )
    rel_path = f"avatars/{secrets.token_hex(8)}{suffix}"
    avatar.save(media_root / rel_path)
    return rel_path


@app.get("/register")
def register_page(request: Request) -> Union[str, Response]:
    """Displays the user registration form."""
    if request.session.get("user_id"):
        return redirect("/dashboard")
    return app.template("register.html")


@app.post("/register")
def register_action(request: Request) -> Union[str, Response]:
    """Processes user registration, hashes password, and creates session."""
    username: str = request.POST.get("username", "").strip()
    name: str = request.POST.get("name", "").strip()
    password: str = request.POST.get("password", "")

    if not username or not name or not password:
        return app.template(
            "register.html",
            {
                "error": "Barcha maydonlarni to'ldirish shart.",
                "username": username,
                "name": name,
            },
        )

    if any(u["username"] == username for u in USERS.values()):
        return app.template(
            "register.html",
            {
                "error": "Bu foydalanuvchi nomi band.",
                "username": username,
                "name": name,
            },
        )

    if len(password) < 6:
        return app.template(
            "register.html",
            {
                "error": "Parol kamida 6 ta belgidan iborat bo'lishi kerak.",
                "username": username,
                "name": name,
            },
        )

    avatar_path: Optional[str] = None
    uploaded_avatar = request.files.get("avatar")
    if uploaded_avatar is not None:
        try:
            avatar_path = save_user_avatar(uploaded_avatar)
        except ValueError as exc:
            return app.template(
                "register.html",
                {
                    "error": str(exc),
                    "username": username,
                    "name": name,
                },
            )

    new_id: int = max(USERS.keys(), default=0) + 1
    user: Dict[str, Any] = {
        "id": new_id,
        "username": username,
        "name": name,
        "avatar": avatar_path,
        "password_hash": hash_password(password),
    }
    USERS[new_id] = user

    request.session["user_id"] = new_id
    return redirect("/dashboard")


@app.get("/login")
def login_page(request: Request) -> Union[str, Response]:
    """Displays the user login form."""
    if request.session.get("user_id"):
        return redirect("/dashboard")
    return app.template("login.html")


@app.post("/login")
def login_action(request: Request) -> Union[str, Response]:
    """Authenticates credentials and establishes a signed session cookie."""
    username: str = request.POST.get("username", "").strip()
    password: str = request.POST.get("password", "")

    user = next((u for u in USERS.values() if u["username"] == username), None)
    if not user or not verify_password(password, user["password_hash"]):
        return app.template(
            "login.html",
            {"error": "Foydalanuvchi nomi yoki parol xato.", "username": username},
        )

    request.session["user_id"] = user["id"]
    return redirect("/dashboard")


@app.post("/logout")
def logout_action(request: Request) -> Response:
    """Terminates the user session and deletes the session cookie."""
    request.session.clear()
    return redirect("/login")


@app.get("/dashboard")
def dashboard_page(request: Request) -> Union[str, Response]:
    """Protected user area, accessible only with an active session."""
    user_id = request.session.get("user_id")
    if not user_id or user_id not in USERS:
        return redirect("/login")

    user = USERS[user_id]
    return app.template("dashboard.html", {"user": user})


@app.post("/dashboard/avatar")
def update_avatar_action(request: Request) -> Union[str, Response]:
    """Uploads or replaces the logged-in user's profile avatar."""
    user_id = request.session.get("user_id")
    if not user_id or user_id not in USERS:
        return redirect("/login")

    user = USERS[user_id]
    uploaded_avatar = request.files.get("avatar")
    if uploaded_avatar is None:
        return app.template(
            "dashboard.html",
            {"user": user, "avatar_error": "Iltimos, rasm faylini tanlang."},
        )

    try:
        user["avatar"] = save_user_avatar(uploaded_avatar)
    except ValueError as exc:
        return app.template("dashboard.html", {"user": user, "avatar_error": str(exc)})

    return redirect("/dashboard")


# ==============================================================================
# REST API Endpoints
# ==============================================================================


@app.get("/api/items")
def list_items(request: Request) -> List[Dict[str, Any]]:
    """Returns a JSON list of all available items."""
    return list(ITEMS.values())


@app.post("/api/items")
def create_item(request: Request) -> Tuple[Dict[str, Any], int]:
    """Creates a new item from JSON payload, returning the item with HTTP 201."""
    try:
        data: Dict[str, Any] = request.json or {}
    except Exception:
        data = {}

    new_id: int = max(ITEMS.keys(), default=0) + 1
    item: Dict[str, Any] = {
        "id": new_id,
        "title": data.get("title", f"Yangi topshiriq #{new_id}"),
        "done": False,
    }
    ITEMS[new_id] = item
    return item, 201


@app.put("/api/items/{id}")
def update_item(request: Request, id: str) -> Dict[str, Any]:
    """Updates an existing item or raises BadRequest/NotFound exceptions."""
    try:
        item_id: int = int(id)
    except ValueError:
        raise BadRequest("Noto'g'ri ID ko'rsatildi.")

    if item_id not in ITEMS:
        raise NotFound(f"ID={item_id} bo'lgan element topilmadi.")

    try:
        data: Dict[str, Any] = request.json or {}
    except Exception:
        data = {}

    ITEMS[item_id]["title"] = data.get("title", ITEMS[item_id]["title"])
    ITEMS[item_id]["done"] = data.get("done", ITEMS[item_id]["done"])
    return ITEMS[item_id]


@app.delete("/api/items/{id}")
def delete_item(request: Request, id: str) -> Dict[str, Any]:
    """Deletes an item by ID or raises NotFound exception."""
    try:
        item_id: int = int(id)
    except ValueError:
        raise BadRequest("Noto'g'ri ID ko'rsatildi.")

    if item_id in ITEMS:
        deleted_item = ITEMS.pop(item_id)
        return {"deleted": True, "item": deleted_item}

    raise NotFound(f"ID={item_id} bo'lgan element topilmadi.")


@app.get("/api/session")
def session_demo(request: Request) -> Dict[str, Any]:
    """Demonstrates session data persistence by incrementing a visits counter."""
    visits: int = request.session.get("visits", 0) + 1
    request.session["visits"] = visits
    return {"visits": visits, "session": request.session}


# ==============================================================================
# Debugger Demonstration
# ==============================================================================


@app.get("/crash")
def crash(request: Request) -> None:
    """Triggers an unhandled ZeroDivisionError to demonstrate the Tailwind debugger."""
    return 1 / 0


# ==============================================================================
# Development Server
# ==============================================================================

if __name__ == "__main__":
    from wsgiref.simple_server import make_server

    print("Routly server ishga tushdi: http://127.0.0.1:8000")
    with make_server("127.0.0.1", 8000, app) as server:
        server.serve_forever()
