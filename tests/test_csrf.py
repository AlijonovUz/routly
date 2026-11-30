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
