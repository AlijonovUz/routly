from webob import Request
from routly import RoutlyApp
from routly.middleware.session import SessionMiddleware


def test_session_set_and_persisted():
    app = RoutlyApp()
    app.add_middleware(SessionMiddleware)

    @app.get("/login")
    def login_handler(request):
        request.session["user_id"] = 123
        request.session["username"] = "abdulbosit"
        return "logged in"

    @app.get("/me")
    def me_handler(request):
        return {
            "user_id": request.session.get("user_id"),
            "username": request.session.get("username"),
        }

    req1 = Request.blank("/login")
    res1 = req1.get_response(app)

    assert res1.status_code == 200
    assert "session=" in res1.headers.get("Set-Cookie", "")

    cookie_val = res1.headers.get("Set-Cookie").split(";")[0].split("=", 1)[1]

    req2 = Request.blank("/me")
    req2.cookies["session"] = cookie_val
    res2 = req2.get_response(app)

    assert res2.status_code == 200
    assert res2.json == {"user_id": 123, "username": "abdulbosit"}


def test_session_clear_deletes_cookie():
    app = RoutlyApp()
    app.add_middleware(SessionMiddleware)

    @app.get("/set")
    def set_handler(request):
        request.session["key"] = "val"
        return "set"

    @app.get("/logout")
    def logout_handler(request):
        request.session.clear()
        return "logged out"

    req1 = Request.blank("/set")
    res1 = req1.get_response(app)
    cookie_val = res1.headers.get("Set-Cookie").split(";")[0].split("=", 1)[1]

    req2 = Request.blank("/logout")
    req2.cookies["session"] = cookie_val
    res2 = req2.get_response(app)

    assert res2.status_code == 200
    set_cookie_header = res2.headers.get("Set-Cookie", "")
    assert (
        'session=""' in set_cookie_header
        or "Max-Age=0" in set_cookie_header
        or "expires=" in set_cookie_header.lower()
    )


def test_session_tampered_cookie_ignored():
    app = RoutlyApp()
    app.add_middleware(SessionMiddleware)

    @app.get("/check")
    def check_handler(request):
        return {"logged_in": "user_id" in request.session}

    req = Request.blank("/check")
    req.cookies["session"] = "eyJhZG1pbiI6IHRydWV9.fake_signature_hash"
    res = req.get_response(app)

    assert res.status_code == 200
    assert res.json == {"logged_in": False}


def test_session_cookie_secure_flag():
    from routly.conf import settings

    orig_sec = getattr(settings, "SESSION_COOKIE_SECURE", False)
    try:
        settings.SESSION_COOKIE_SECURE = True
        app = RoutlyApp()
        app.add_middleware(SessionMiddleware)

        @app.get("/login")
        def login_handler(request):
            request.session["auth"] = True
            return "OK"

        req = Request.blank("/login")
        res = req.get_response(app)
        assert res.status_code == 200
        assert "secure" in res.headers.get("Set-Cookie", "").lower()
    finally:
        settings.SESSION_COOKIE_SECURE = orig_sec
