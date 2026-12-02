from types import SimpleNamespace
import pytest
from webob import Request

from routly import Router, RoutlyApp
from routly.conf import settings
from routly.decorators import (
    is_authenticated,
    login_required,
    rate_limit,
    require_api_key,
    require_https,
    require_permissions,
    require_role,
    reset_rate_limits,
)
from routly.middleware import BaseMiddleware, RateLimitMiddleware, SessionMiddleware
from routly.testing import TestClient


def test_rate_limit_decorator_shared_scope_and_metadata():
    reset_rate_limits()
    orig_enabled = settings.RATE_LIMIT_ENABLED
    try:
        settings.RATE_LIMIT_ENABLED = True
        app = RoutlyApp()

        @app.post("/login")
        @rate_limit(requests=2, window=60, scope="auth")
        def login(request):
            return {"ok": True}

        @app.post("/register")
        @rate_limit(requests=2, window=60, scope="auth")
        def register(request):
            return {"created": True}, 201

        assert login.__name__ == "login"

        res1 = Request.blank(
            "/login", method="POST", headers={"Accept": "application/json"}
        ).get_response(app)
        assert res1.status_code == 200
        assert res1.headers["X-RateLimit-Limit"] == "2"
        assert res1.headers["X-RateLimit-Remaining"] == "1"

        res2 = Request.blank(
            "/register", method="POST", headers={"Accept": "application/json"}
        ).get_response(app)
        assert res2.status_code == 201
        assert res2.headers["X-RateLimit-Remaining"] == "0"

        res3 = Request.blank(
            "/login", method="POST", headers={"Accept": "application/json"}
        ).get_response(app)
        assert res3.status_code == 429
        assert res3.headers["X-RateLimit-Limit"] == "2"
        assert res3.headers["X-RateLimit-Remaining"] == "0"
        assert int(res3.headers["Retry-After"]) >= 1
    finally:
        reset_rate_limits()
        settings.RATE_LIMIT_ENABLED = orig_enabled


def test_rate_limit_decorator_preserves_stricter_headers_with_middleware():
    reset_rate_limits()
    orig_enabled = settings.RATE_LIMIT_ENABLED
    orig_requests = settings.RATE_LIMIT_REQUESTS
    orig_window = settings.RATE_LIMIT_WINDOW
    try:
        settings.RATE_LIMIT_ENABLED = True
        settings.RATE_LIMIT_REQUESTS = 100
        settings.RATE_LIMIT_WINDOW = 60

        app = RoutlyApp()
        app.add_middleware(RateLimitMiddleware())

        @app.get("/strict/{item_id:int}")
        @rate_limit(requests=3, window=60)
        def strict_view(request, item_id):
            return {"item_id": item_id}

        res = Request.blank("/strict/5").get_response(app)
        assert res.status_code == 200
        assert res.json == {"item_id": 5}
        assert res.headers["X-RateLimit-Limit"] == "3"
        assert res.headers["X-RateLimit-Remaining"] == "2"
    finally:
        reset_rate_limits()
        settings.RATE_LIMIT_ENABLED = orig_enabled
        settings.RATE_LIMIT_REQUESTS = orig_requests
        settings.RATE_LIMIT_WINDOW = orig_window


def test_is_authenticated_works_as_decorator_and_guard():
    app = RoutlyApp()
    app.add_middleware(SessionMiddleware)

    @app.post("/login")
    def login(request):
        request.session["user_id"] = 42
        return {"logged_in": True}

    @app.get("/decorator-me")
    @is_authenticated
    def decorator_me(request):
        return {"mode": "decorator", "id": request.session["user_id"]}

    @app.get("/guard-me", dependencies=[is_authenticated])
    def guard_me(request):
        return {"mode": "guard", "id": request.session["user_id"]}

    assert decorator_me.__name__ == "decorator_me"
    client = TestClient(app)

    assert (
        client.get("/decorator-me", headers={"Accept": "application/json"}).status_code
        == 401
    )
    assert (
        client.get("/guard-me", headers={"Accept": "application/json"}).status_code
        == 401
    )

    client.post("/login")
    assert client.get("/decorator-me").json == {"mode": "decorator", "id": 42}
    assert client.get("/guard-me").json == {"mode": "guard", "id": 42}


def test_login_required_works_with_and_without_parens_and_as_guard():
    app = RoutlyApp()
    app.add_middleware(SessionMiddleware)

    @app.post("/signin")
    def signin(request):
        request.session["user_id"] = 7
        return "ok"

    @app.get("/bare-decorator")
    @login_required
    def bare_view(request):
        return "bare"

    @app.get("/custom-decorator")
    @login_required("/auth/signin")
    def custom_view(request):
        return "custom"

    @app.get("/bare-guard", dependencies=[login_required])
    def bare_guard(request):
        return "guard-bare"

    @app.get("/custom-guard", dependencies=[login_required("/auth/signin")])
    def custom_guard(request):
        return "guard-custom"

    client = TestClient(app)

    res_bare = client.get("/bare-decorator")
    assert res_bare.status_code == 302
    assert res_bare.location.endswith("/login")

    res_custom = client.get("/custom-decorator")
    assert res_custom.status_code == 302
    assert res_custom.location.endswith("/auth/signin")

    res_gbare = client.get("/bare-guard")
    assert res_gbare.status_code == 302
    assert res_gbare.location.endswith("/login")

    res_gcustom = client.get("/custom-guard")
    assert res_gcustom.status_code == 302
    assert res_gcustom.location.endswith("/auth/signin")

    client.post("/signin")
    assert client.get("/bare-decorator").text == "bare"
    assert client.get("/custom-decorator").text == "custom"
    assert client.get("/bare-guard").text == "guard-bare"
    assert client.get("/custom-guard").text == "guard-custom"


def test_require_role_and_permissions_both_modes():
    app = RoutlyApp()
    app.add_middleware(SessionMiddleware)
    admin_router = Router(
        prefix="/admin", dependencies=[require_role("admin", "owner")]
    )

    @app.post("/session")
    def set_session(request):
        request.session.update(request.json)
        return {"ok": True}

    @admin_router.get("/panel")
    def panel(request):
        return {"panel": True}

    @app.get("/staff")
    @require_role("staff", "admin")
    def staff(request):
        return {"staff": True}

    @app.delete("/posts/{post_id:int}")
    @require_permissions("posts.read", "posts.delete")
    def delete_post(request, post_id):
        return {"deleted": post_id}

    app.include_router(admin_router)
    client = TestClient(app)

    assert (
        client.get("/admin/panel", headers={"Accept": "application/json"}).status_code
        == 401
    )
    assert (
        client.get("/staff", headers={"Accept": "application/json"}).status_code == 401
    )
    assert (
        client.delete("/posts/1", headers={"Accept": "application/json"}).status_code
        == 401
    )

    client.post(
        "/session", json={"user_id": 1, "role": "member", "permissions": ["posts.read"]}
    )
    assert (
        client.get("/admin/panel", headers={"Accept": "application/json"}).status_code
        == 403
    )
    assert (
        client.get("/staff", headers={"Accept": "application/json"}).status_code == 403
    )
    assert (
        client.delete("/posts/1", headers={"Accept": "application/json"}).status_code
        == 403
    )

    client.post(
        "/session",
        json={
            "user_id": 1,
            "role": "admin",
            "permissions": ["posts.read", "posts.delete"],
        },
    )
    assert client.get("/admin/panel").status_code == 200
    assert client.get("/staff").json == {"staff": True}
    assert client.delete("/posts/9").json == {"deleted": 9}


def test_decorators_work_with_custom_request_user():
    class FakeAuthMiddleware(BaseMiddleware):
        def process_request(self, request):
            mode = request.headers.get("X-Mock-User")
            if mode == "anon":
                request.user = SimpleNamespace(is_authenticated=False)
            elif mode == "editor":
                request.user = SimpleNamespace(
                    is_authenticated=True,
                    role="editor",
                    permissions=["articles.edit"],
                )
            return None

    app = RoutlyApp()
    app.add_middleware(FakeAuthMiddleware())

    @app.post("/articles")
    @require_role("editor", "admin")
    @require_permissions("articles.edit")
    def edit_article(request):
        return {"edited": True}

    client = TestClient(app)
    assert (
        client.post(
            "/articles",
            headers={"X-Mock-User": "anon", "Accept": "application/json"},
        ).status_code
        == 401
    )
    assert client.post("/articles", headers={"X-Mock-User": "editor"}).json == {
        "edited": True
    }


def test_require_api_key_and_require_https_both_modes():
    orig_keys = settings.API_KEYS
    try:
        settings.API_KEYS = ["global-secret-1"]
        app = RoutlyApp()

        @app.get("/global-key")
        @require_api_key()
        def global_key_view(request):
            return {"ok": True}

        @app.get(
            "/custom-key",
            dependencies=[require_api_key("svc-token", header_name="X-Service-Token")],
        )
        def custom_key_view(request):
            return {"svc": True}

        @app.get("/ssl-decorator")
        @require_https
        def ssl_decorator(request):
            return "ssl"

        @app.get("/ssl-guard", dependencies=[require_https])
        def ssl_guard(request):
            return "ssl"

        client = TestClient(app)
        assert (
            client.get(
                "/global-key", headers={"Accept": "application/json"}
            ).status_code
            == 401
        )
        assert (
            client.get(
                "/global-key", headers={"X-API-Key": "global-secret-1"}
            ).status_code
            == 200
        )
        assert (
            client.get(
                "/custom-key", headers={"Accept": "application/json"}
            ).status_code
            == 401
        )
        assert (
            client.get(
                "/custom-key", headers={"X-Service-Token": "svc-token"}
            ).status_code
            == 200
        )

        @app.get("/bare-key")
        @require_api_key
        def bare_key_view(request):
            return {"bare": True}

        @app.get("/bare-key-guard", dependencies=[require_api_key])
        def bare_key_guard_view(request):
            return {"bare_guard": True}

        assert client.get("/bare-key").status_code == 401
        assert (
            client.get(
                "/bare-key", headers={"X-API-Key": "global-secret-1"}
            ).status_code
            == 200
        )
        assert (
            client.get(
                "/bare-key-guard", headers={"X-API-Key": "global-secret-1"}
            ).status_code
            == 200
        )

        assert (
            client.get(
                "/ssl-decorator", headers={"Accept": "application/json"}
            ).status_code
            == 403
        )
        assert (
            client.get("/ssl-guard", headers={"Accept": "application/json"}).status_code
            == 403
        )
        assert (
            client.get("/ssl-decorator", headers={"X-Forwarded-Proto": "https"}).text
            == "ssl"
        )
        assert (
            TestClient(app, base_url="https://localhost").get("/ssl-guard").text
            == "ssl"
        )
    finally:
        settings.API_KEYS = orig_keys


def test_dual_guard_rejects_invalid_target_type():
    with pytest.raises(TypeError, match="Expected a Request or view handler callable"):
        is_authenticated(12345)
