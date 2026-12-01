from webob import Request
from routly import RoutlyApp
from routly.conf import settings
from routly.middleware.security import SecurityMiddleware


def test_security_middleware_default_headers():
    app = RoutlyApp()
    app.add_middleware(SecurityMiddleware)

    @app.get("/secure")
    def secure_handler(request):
        return "secure content"

    req = Request.blank("/secure")
    res = req.get_response(app)

    assert res.status_code == 200
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"
    assert res.headers.get("Referrer-Policy") == "same-origin"
    assert res.headers.get("X-XSS-Protection") == "1; mode=block"
    assert "Strict-Transport-Security" not in res.headers


def test_security_middleware_custom_frame_options():
    orig_frame = getattr(settings, "SECURE_FRAME_OPTIONS", "DENY")
    try:
        settings.SECURE_FRAME_OPTIONS = "SAMEORIGIN"
        app = RoutlyApp()
        app.add_middleware(SecurityMiddleware)

        @app.get("/frame")
        def frame_handler(request):
            return "frame content"

        req = Request.blank("/frame")
        res = req.get_response(app)

        assert res.headers.get("X-Frame-Options") == "SAMEORIGIN"
    finally:
        settings.SECURE_FRAME_OPTIONS = orig_frame


def test_security_middleware_hsts():
    orig_hsts = getattr(settings, "SECURE_HSTS_SECONDS", 0)
    orig_sub = getattr(settings, "SECURE_HSTS_INCLUDE_SUBDOMAINS", False)
    try:
        settings.SECURE_HSTS_SECONDS = 31536000
        settings.SECURE_HSTS_INCLUDE_SUBDOMAINS = True
        app = RoutlyApp()
        app.add_middleware(SecurityMiddleware)

        @app.get("/hsts")
        def hsts_handler(request):
            return "hsts content"

        req = Request.blank("/hsts")
        res = req.get_response(app)

        assert (
            res.headers.get("Strict-Transport-Security")
            == "max-age=31536000; includeSubDomains"
        )
    finally:
        settings.SECURE_HSTS_SECONDS = orig_hsts
        settings.SECURE_HSTS_INCLUDE_SUBDOMAINS = orig_sub


def test_security_middleware_allowed_hosts_success():
    orig_hosts = getattr(settings, "ALLOWED_HOSTS", ["*"])
    try:
        settings.ALLOWED_HOSTS = ["mywebsite.com", ".subdomain.org", "localhost"]
        app = RoutlyApp()
        app.add_middleware(SecurityMiddleware)

        @app.get("/test")
        def test_handler(request):
            return "ok"

        req1 = Request.blank("http://mywebsite.com/test")
        res1 = req1.get_response(app)
        assert res1.status_code == 200

        req2 = Request.blank("http://api.subdomain.org/test")
        res2 = req2.get_response(app)
        assert res2.status_code == 200
    finally:
        settings.ALLOWED_HOSTS = orig_hosts


def test_security_middleware_disallowed_host_raises_bad_request():
    orig_hosts = getattr(settings, "ALLOWED_HOSTS", ["*"])
    try:
        settings.ALLOWED_HOSTS = ["mywebsite.com"]
        app = RoutlyApp()
        app.add_middleware(SecurityMiddleware)

        @app.get("/test")
        def test_handler(request):
            return "ok"

        req = Request.blank("http://evil-attacker.com/test")
        res = req.get_response(app)
        assert res.status_code == 400
        assert "Invalid HTTP_HOST header" in res.text
    finally:
        settings.ALLOWED_HOSTS = orig_hosts
