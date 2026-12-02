from webob import Request
from routly import RoutlyApp
from routly.middleware.csrf import CsrfMiddleware


def test_csrf_middleware_sets_cookie_on_get():
    app = RoutlyApp()
    app.add_middleware(CsrfMiddleware)

    @app.get("/login")
    def login_form(request):
        return "Login"

    req = Request.blank("/login")
    res = req.get_response(app)
    assert res.status_code == 200
    assert "csrftoken=" in res.headers.get("Set-Cookie", "")


def test_csrf_middleware_blocks_post_without_cookie():
    app = RoutlyApp()
    app.add_middleware(CsrfMiddleware)

    @app.post("/login")
    def login_action(request):
        return "Logged In"

    req = Request.blank("/login", method="POST", POST={"csrf_token": "some-token"})
    res = req.get_response(app)
    assert res.status_code == 403
    assert "CSRF cookie not set" in res.text


def test_csrf_middleware_blocks_post_with_missing_submitted_token():
    app = RoutlyApp()
    app.add_middleware(CsrfMiddleware)

    @app.post("/login")
    def login_action(request):
        return "Logged In"

    req = Request.blank("/login", method="POST")
    req.cookies["csrftoken"] = "secret123"
    res = req.get_response(app)
    assert res.status_code == 403
    assert "CSRF token missing" in res.text


def test_csrf_middleware_blocks_post_with_incorrect_token():
    app = RoutlyApp()
    app.add_middleware(CsrfMiddleware)

    @app.post("/login")
    def login_action(request):
        return "Logged In"

    req = Request.blank("/login", method="POST", POST={"csrf_token": "wrong-token"})
    req.cookies["csrftoken"] = "secret123"
    res = req.get_response(app)
    assert res.status_code == 403
    assert "CSRF verification failed" in res.text


def test_csrf_middleware_allows_post_with_valid_form_token():
    app = RoutlyApp()
    app.add_middleware(CsrfMiddleware)

    @app.post("/login")
    def login_action(request):
        return "Logged In"

    req = Request.blank("/login", method="POST", POST={"csrf_token": "secret123"})
    req.cookies["csrftoken"] = "secret123"
    res = req.get_response(app)
    assert res.status_code == 200
    assert res.text == "Logged In"


def test_csrf_middleware_allows_post_with_valid_header_token():
    app = RoutlyApp()
    app.add_middleware(CsrfMiddleware)

    @app.post("/api/action")
    def api_action(request):
        return "API OK"

    req = Request.blank(
        "/api/action", method="POST", headers={"X-CSRFToken": "secret123"}
    )
    req.cookies["csrftoken"] = "secret123"
    res = req.get_response(app)
    assert res.status_code == 200
    assert res.text == "API OK"


def test_csrf_template_helpers(tmp_path):
    from routly.conf import settings

    orig_templates = settings.TEMPLATES
    try:
        settings.TEMPLATES = [{"DIRS": [tmp_path]}]
        tpl = tmp_path / "form.html"
        tpl.write_text(
            '<form>{{ csrf_input() }}<meta content="{{ csrf_token() }}"></form>',
            encoding="utf-8",
        )

        app = RoutlyApp()
        app.add_middleware(CsrfMiddleware)

        @app.get("/view-form")
        def view_form(request):
            return app.template("form.html")

        req = Request.blank("/view-form")
        res = req.get_response(app)
        assert res.status_code == 200
        assert "name='csrf_token'" in res.text
        assert "value='" in res.text
        assert '<meta content="' in res.text
    finally:
        settings.TEMPLATES = orig_templates


def test_csrf_cookie_secure_flag():
    from routly.conf import settings

    orig_sec = getattr(settings, "CSRF_COOKIE_SECURE", False)
    try:
        settings.CSRF_COOKIE_SECURE = True
        app = RoutlyApp()
        app.add_middleware(CsrfMiddleware)

        @app.get("/form")
        def form_handler(request):
            return "OK"

        req = Request.blank("/form")
        res = req.get_response(app)
        assert res.status_code == 200
        assert "secure" in res.headers.get("Set-Cookie", "").lower()
    finally:
        settings.CSRF_COOKIE_SECURE = orig_sec


def test_csrf_exempt_paths_and_decorator_and_router_guard():
    from routly import Router
    from routly.conf import settings
    from routly.decorators import csrf_exempt, require_api_key

    orig_exempt = getattr(settings, "CSRF_EXEMPT_PATHS", [])
    orig_keys = getattr(settings, "API_KEYS", [])
    try:
        settings.CSRF_EXEMPT_PATHS = ["/webhooks/*", "/exact-exempt"]
        settings.API_KEYS = ["secret-key"]

        app = RoutlyApp()
        app.add_middleware(CsrfMiddleware)

        @app.post("/webhooks/stripe")
        def stripe_hook(request):
            return {"ok": True}

        @app.post("/exact-exempt")
        def exact_hook(request):
            return {"exact": True}

        @app.post("/api/public")
        @csrf_exempt
        def exempt_view(request):
            return {"exempt": "below"}

        @csrf_exempt
        @app.post("/api/public-above")
        def exempt_above_view(request):
            return {"exempt": "above"}

        @app.post("/api/secured")
        @csrf_exempt
        @require_api_key()
        def secured_view(request):
            return {"secured": True}

        @app.post("/api/secured-reversed")
        @require_api_key()
        @csrf_exempt
        def secured_reversed_view(request):
            return {"secured": "reversed"}

        @app.post("/protected")
        def protected_view(request):
            return {"ok": True}

        api_router = Router(prefix="/v2", dependencies=[csrf_exempt])

        @api_router.post("/orders")
        def create_order(request):
            return {"order": "created"}

        app.include_router(api_router)

        assert (
            Request.blank("/webhooks/stripe", method="POST")
            .get_response(app)
            .status_code
            == 200
        )
        assert (
            Request.blank("/exact-exempt", method="POST").get_response(app).status_code
            == 200
        )
        assert (
            Request.blank("/api/public", method="POST").get_response(app).status_code
            == 200
        )
        assert (
            Request.blank("/api/public-above", method="POST")
            .get_response(app)
            .status_code
            == 200
        )
        assert (
            Request.blank("/v2/orders", method="POST").get_response(app).status_code
            == 200
        )

        secured_denied = Request.blank("/api/secured", method="POST").get_response(app)
        assert secured_denied.status_code == 401

        secured_ok = Request.blank(
            "/api/secured", method="POST", headers={"X-API-Key": "secret-key"}
        ).get_response(app)
        assert secured_ok.status_code == 200
        assert secured_ok.json == {"secured": True}

        rev_ok = Request.blank(
            "/api/secured-reversed", method="POST", headers={"X-API-Key": "secret-key"}
        ).get_response(app)
        assert rev_ok.status_code == 200
        assert rev_ok.json == {"secured": "reversed"}

        blocked = Request.blank("/protected", method="POST").get_response(app)
        assert blocked.status_code == 403
    finally:
        settings.CSRF_EXEMPT_PATHS = orig_exempt
        settings.API_KEYS = orig_keys
