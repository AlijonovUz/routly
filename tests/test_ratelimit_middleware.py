from webob import Request

from routly import RoutlyApp
from routly.conf import settings
from routly.middleware.ratelimit import RateLimitMiddleware


def test_ratelimit_allows_within_limit_and_blocks_exceeding():
    orig_enabled = settings.RATE_LIMIT_ENABLED
    orig_requests = settings.RATE_LIMIT_REQUESTS
    orig_window = settings.RATE_LIMIT_WINDOW
    try:
        settings.RATE_LIMIT_ENABLED = True
        settings.RATE_LIMIT_REQUESTS = 2
        settings.RATE_LIMIT_WINDOW = 60

        app = RoutlyApp()
        limiter = RateLimitMiddleware()
        app.add_middleware(limiter)

        @app.get("/api/data")
        def data(request):
            return {"data": "ok"}

        res1 = Request.blank(
            "/api/data", headers={"Accept": "application/json"}
        ).get_response(app)
        assert res1.status_code == 200
        assert res1.headers["X-RateLimit-Limit"] == "2"
        assert res1.headers["X-RateLimit-Remaining"] == "1"

        res2 = Request.blank(
            "/api/data", headers={"Accept": "application/json"}
        ).get_response(app)
        assert res2.status_code == 200
        assert res2.headers["X-RateLimit-Remaining"] == "0"

        res3 = Request.blank(
            "/api/data", headers={"Accept": "application/json"}
        ).get_response(app)
        assert res3.status_code == 429
        assert res3.headers["X-RateLimit-Limit"] == "2"
        assert res3.headers["X-RateLimit-Remaining"] == "0"
        assert int(res3.headers["Retry-After"]) >= 1
        assert res3.json["status_code"] == 429
    finally:
        settings.RATE_LIMIT_ENABLED = orig_enabled
        settings.RATE_LIMIT_REQUESTS = orig_requests
        settings.RATE_LIMIT_WINDOW = orig_window


def test_ratelimit_tracks_clients_independently():
    orig_enabled = settings.RATE_LIMIT_ENABLED
    orig_requests = settings.RATE_LIMIT_REQUESTS
    orig_window = settings.RATE_LIMIT_WINDOW
    try:
        settings.RATE_LIMIT_ENABLED = True
        settings.RATE_LIMIT_REQUESTS = 1
        settings.RATE_LIMIT_WINDOW = 60

        app = RoutlyApp()
        app.add_middleware(RateLimitMiddleware())

        @app.get("/limited")
        def limited(request):
            return "ok"

        req_a1 = Request.blank("/limited")
        req_a1.headers["X-Forwarded-For"] = "198.51.100.1"
        assert req_a1.get_response(app).status_code == 200

        req_a2 = Request.blank("/limited")
        req_a2.headers["X-Forwarded-For"] = "198.51.100.1"
        assert req_a2.get_response(app).status_code == 429

        req_b1 = Request.blank("/limited")
        req_b1.headers["X-Forwarded-For"] = "198.51.100.2"
        assert req_b1.get_response(app).status_code == 200
    finally:
        settings.RATE_LIMIT_ENABLED = orig_enabled
        settings.RATE_LIMIT_REQUESTS = orig_requests
        settings.RATE_LIMIT_WINDOW = orig_window


def test_ratelimit_window_expiry_and_reset(monkeypatch):
    orig_enabled = settings.RATE_LIMIT_ENABLED
    orig_requests = settings.RATE_LIMIT_REQUESTS
    orig_window = settings.RATE_LIMIT_WINDOW
    try:
        settings.RATE_LIMIT_ENABLED = True
        settings.RATE_LIMIT_REQUESTS = 1
        settings.RATE_LIMIT_WINDOW = 10

        now = 100.0
        monkeypatch.setattr("routly.middleware.ratelimit.time.monotonic", lambda: now)

        app = RoutlyApp()
        limiter = RateLimitMiddleware()
        app.add_middleware(limiter)

        @app.get("/check")
        def check(request):
            return "ok"

        assert Request.blank("/check").get_response(app).status_code == 200
        assert Request.blank("/check").get_response(app).status_code == 429

        now = 111.0
        assert Request.blank("/check").get_response(app).status_code == 200

        assert Request.blank("/check").get_response(app).status_code == 429
        limiter.reset()
        assert Request.blank("/check").get_response(app).status_code == 200
    finally:
        settings.RATE_LIMIT_ENABLED = orig_enabled
        settings.RATE_LIMIT_REQUESTS = orig_requests
        settings.RATE_LIMIT_WINDOW = orig_window


def test_ratelimit_disabled_skips_enforcement():
    orig_enabled = settings.RATE_LIMIT_ENABLED
    orig_requests = settings.RATE_LIMIT_REQUESTS
    try:
        settings.RATE_LIMIT_ENABLED = False
        settings.RATE_LIMIT_REQUESTS = 1

        app = RoutlyApp()
        app.add_middleware(RateLimitMiddleware())

        @app.get("/open")
        def open_view(request):
            return "ok"

        assert Request.blank("/open").get_response(app).status_code == 200
        assert Request.blank("/open").get_response(app).status_code == 200
    finally:
        settings.RATE_LIMIT_ENABLED = orig_enabled
        settings.RATE_LIMIT_REQUESTS = orig_requests


def test_ratelimit_endpoint_scope_setting_isolates_paths():
    orig_enabled = settings.RATE_LIMIT_ENABLED
    orig_requests = settings.RATE_LIMIT_REQUESTS
    orig_window = settings.RATE_LIMIT_WINDOW
    orig_scope = settings.RATE_LIMIT_SCOPE
    try:
        settings.RATE_LIMIT_ENABLED = True
        settings.RATE_LIMIT_REQUESTS = 1
        settings.RATE_LIMIT_WINDOW = 60
        settings.RATE_LIMIT_SCOPE = "endpoint"

        app = RoutlyApp()
        app.add_middleware(RateLimitMiddleware())

        @app.get("/one")
        def one(request):
            return "one"

        @app.get("/two")
        def two(request):
            return "two"

        assert Request.blank("/one").get_response(app).status_code == 200
        assert Request.blank("/one").get_response(app).status_code == 429
        assert Request.blank("/two").get_response(app).status_code == 200
    finally:
        settings.RATE_LIMIT_ENABLED = orig_enabled
        settings.RATE_LIMIT_REQUESTS = orig_requests
        settings.RATE_LIMIT_WINDOW = orig_window
        settings.RATE_LIMIT_SCOPE = orig_scope


def test_ratelimit_exempt_paths_bypass_global_limit():
    orig_enabled = settings.RATE_LIMIT_ENABLED
    orig_requests = settings.RATE_LIMIT_REQUESTS
    orig_window = settings.RATE_LIMIT_WINDOW
    orig_exempt = settings.RATE_LIMIT_EXEMPT_PATHS
    try:
        settings.RATE_LIMIT_ENABLED = True
        settings.RATE_LIMIT_REQUESTS = 1
        settings.RATE_LIMIT_WINDOW = 60
        settings.RATE_LIMIT_EXEMPT_PATHS = ["/health", "/webhooks/*"]

        app = RoutlyApp()
        app.add_middleware(RateLimitMiddleware())

        @app.get("/health")
        def health(request):
            return "ok"

        @app.post("/webhooks/stripe")
        def stripe_webhook(request):
            return "received"

        @app.get("/normal")
        def normal(request):
            return "normal"

        for _ in range(3):
            res_health = Request.blank("/health").get_response(app)
            assert res_health.status_code == 200
            assert "X-RateLimit-Limit" not in res_health.headers

            res_hook = Request.blank("/webhooks/stripe", method="POST").get_response(
                app
            )
            assert res_hook.status_code == 200

        assert Request.blank("/normal").get_response(app).status_code == 200
        assert Request.blank("/normal").get_response(app).status_code == 429
    finally:
        settings.RATE_LIMIT_ENABLED = orig_enabled
        settings.RATE_LIMIT_REQUESTS = orig_requests
        settings.RATE_LIMIT_WINDOW = orig_window
        settings.RATE_LIMIT_EXEMPT_PATHS = orig_exempt
