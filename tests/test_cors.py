from webob import Request
from routly import RoutlyApp
from routly.conf import settings
from routly.middleware.cors import CorsMiddleware


def test_cors_default_allow_all_origins_on_get():
    app = RoutlyApp()
    app.add_middleware(CorsMiddleware)

    @app.get("/data")
    def data_handler(request):
        return {"hello": "world"}

    req = Request.blank("/data", headers={"Origin": "http://client.com"})
    res = req.get_response(app)

    assert res.status_code == 200
    assert res.headers.get("Access-Control-Allow-Origin") == "*"
    assert "Origin" in res.headers.get("Vary", "")


def test_cors_preflight_options_success():
    app = RoutlyApp()
    app.add_middleware(CorsMiddleware)

    req = Request.blank(
        "/api/action",
        method="OPTIONS",
        headers={
            "Origin": "http://app.com",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "X-Custom-Header",
        },
    )
    res = req.get_response(app)

    assert res.status_code == 200
    assert res.headers.get("Access-Control-Allow-Origin") == "*"
    assert "POST" in res.headers.get("Access-Control-Allow-Methods", "")
    assert res.headers.get("Access-Control-Allow-Headers") == "X-Custom-Header"
    assert res.headers.get("Access-Control-Max-Age") == "86400"


def test_cors_restricted_origins_allowed():
    orig_origins = (
        settings.CORS_ALLOWED_ORIGINS
        if hasattr(settings, "CORS_ALLOWED_ORIGINS")
        else None
    )
    try:
        settings.CORS_ALLOWED_ORIGINS = ["http://trusted.com"]
        app = RoutlyApp()
        app.add_middleware(CorsMiddleware)

        @app.get("/items")
        def items_handler(request):
            return ["a", "b"]

        req = Request.blank("/items", headers={"Origin": "http://trusted.com"})
        res = req.get_response(app)

        assert res.status_code == 200
        assert res.headers.get("Access-Control-Allow-Origin") == "http://trusted.com"
    finally:
        if orig_origins is not None:
            settings.CORS_ALLOWED_ORIGINS = orig_origins
        elif hasattr(settings, "CORS_ALLOWED_ORIGINS"):
            delattr(settings, "CORS_ALLOWED_ORIGINS")


def test_cors_restricted_origins_disallowed_preflight():
    orig_origins = (
        settings.CORS_ALLOWED_ORIGINS
        if hasattr(settings, "CORS_ALLOWED_ORIGINS")
        else None
    )
    try:
        settings.CORS_ALLOWED_ORIGINS = ["http://trusted.com"]
        app = RoutlyApp()
        app.add_middleware(CorsMiddleware)

        req = Request.blank(
            "/items",
            method="OPTIONS",
            headers={"Origin": "http://attacker.com"},
        )
        res = req.get_response(app)

        assert res.status_code == 403
    finally:
        if orig_origins is not None:
            settings.CORS_ALLOWED_ORIGINS = orig_origins
        elif hasattr(settings, "CORS_ALLOWED_ORIGINS"):
            delattr(settings, "CORS_ALLOWED_ORIGINS")


def test_cors_credentials_enabled():
    orig_cred = (
        settings.CORS_ALLOWED_CREDENTIALS
        if hasattr(settings, "CORS_ALLOWED_CREDENTIALS")
        else None
    )
    try:
        settings.CORS_ALLOWED_CREDENTIALS = True
        app = RoutlyApp()
        app.add_middleware(CorsMiddleware)

        @app.get("/profile")
        def profile_handler(request):
            return {"user": "ali"}

        req = Request.blank("/profile", headers={"Origin": "http://frontend.com"})
        res = req.get_response(app)

        assert res.status_code == 200
        assert res.headers.get("Access-Control-Allow-Origin") == "http://frontend.com"
        assert res.headers.get("Access-Control-Allow-Credentials") == "true"
    finally:
        if orig_cred is not None:
            settings.CORS_ALLOWED_CREDENTIALS = orig_cred
        elif hasattr(settings, "CORS_ALLOWED_CREDENTIALS"):
            delattr(settings, "CORS_ALLOWED_CREDENTIALS")


def test_cors_request_without_origin_header():
    app = RoutlyApp()
    app.add_middleware(CorsMiddleware)

    @app.get("/public")
    def public_handler(request):
        return "public"

    req = Request.blank("/public")
    res = req.get_response(app)

    assert res.status_code == 200
    assert "Access-Control-Allow-Origin" not in res.headers


def test_cors_expose_headers():
    orig_expose = getattr(settings, "CORS_EXPOSE_HEADERS", None)
    try:
        settings.CORS_EXPOSE_HEADERS = ["X-RateLimit-Remaining", "Content-Disposition"]
        app = RoutlyApp()
        app.add_middleware(CorsMiddleware)

        @app.get("/api/data")
        def data_handler(request):
            return {"ok": True}

        res = Request.blank(
            "/api/data", headers={"Origin": "http://frontend.com"}
        ).get_response(app)
        assert res.status_code == 200
        assert (
            res.headers.get("Access-Control-Expose-Headers")
            == "X-RateLimit-Remaining, Content-Disposition"
        )
    finally:
        if orig_expose is not None:
            settings.CORS_EXPOSE_HEADERS = orig_expose
        elif hasattr(settings, "CORS_EXPOSE_HEADERS"):
            delattr(settings, "CORS_EXPOSE_HEADERS")
