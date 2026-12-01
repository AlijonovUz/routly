from webob import Request

from routly import RoutlyApp
from routly.conf import settings
from routly.middleware.logging import LoggingMiddleware


def test_logging_middleware_outputs_plain_format(capsys):
    orig_enabled = settings.LOGGING_ENABLED
    orig_colors = settings.LOGGING_COLORS
    try:
        settings.LOGGING_ENABLED = True
        settings.LOGGING_COLORS = False

        app = RoutlyApp()
        app.add_middleware(LoggingMiddleware)

        @app.get("/ping")
        def ping(request):
            return {"ok": True}

        req = Request.blank("/ping")
        req.headers["X-Forwarded-For"] = "203.0.113.9, 10.0.0.1"
        res = req.get_response(app)

        assert res.status_code == 200
        out = capsys.readouterr().out
        assert "200 OK" in out
        assert "GET /ping" in out
        assert "ms)" in out
        assert "203.0.113.9" in out
        assert "\033[" not in out
    finally:
        settings.LOGGING_ENABLED = orig_enabled
        settings.LOGGING_COLORS = orig_colors


def test_logging_middleware_outputs_ansi_colors_for_statuses(capsys):
    orig_enabled = settings.LOGGING_ENABLED
    orig_colors = settings.LOGGING_COLORS
    try:
        settings.LOGGING_ENABLED = True
        settings.LOGGING_COLORS = True

        app = RoutlyApp()
        app.add_middleware(LoggingMiddleware)

        @app.get("/ok")
        def ok(request):
            return "ok"

        Request.blank("/ok").get_response(app)
        out_ok = capsys.readouterr().out
        assert "\033[92m200 OK\033[0m" in out_ok

        Request.blank("/missing").get_response(app)
        out_404 = capsys.readouterr().out
        assert "\033[93m404 Not Found\033[0m" in out_404
    finally:
        settings.LOGGING_ENABLED = orig_enabled
        settings.LOGGING_COLORS = orig_colors


def test_logging_middleware_disabled(capsys):
    orig_enabled = settings.LOGGING_ENABLED
    try:
        settings.LOGGING_ENABLED = False

        app = RoutlyApp()
        app.add_middleware(LoggingMiddleware)

        @app.get("/quiet")
        def quiet(request):
            return "shh"

        res = Request.blank("/quiet").get_response(app)
        assert res.status_code == 200
        assert capsys.readouterr().out == ""
    finally:
        settings.LOGGING_ENABLED = orig_enabled
