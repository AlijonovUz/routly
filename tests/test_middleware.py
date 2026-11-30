from webob import Request
from routly import RoutlyApp
from routly.http import Response
from routly.middleware import BaseMiddleware, MiddlewareManager


class CustomHeaderMiddleware(BaseMiddleware):
    def process_response(self, request, response):
        response.headers["X-Custom-Header"] = "Routly"
        return response


class BlockMiddleware(BaseMiddleware):
    def process_request(self, request):
        if request.path == "/blocked":
            return Response("Forbidden", status_code=403)
        return None


class OrderTrackerMiddlewareA(BaseMiddleware):
    def process_response(self, request, response):
        order = response.headers.get("X-Order", "")
        response.headers["X-Order"] = order + "A"
        return response


class OrderTrackerMiddlewareB(BaseMiddleware):
    def process_response(self, request, response):
        order = response.headers.get("X-Order", "")
        response.headers["X-Order"] = order + "B"
        return response


def test_base_middleware_defaults():
    mw = BaseMiddleware()
    req = Request.blank("/")
    res = Response("OK")
    assert mw.process_request(req) is None
    assert mw.process_response(req, res) is res


def test_middleware_process_response():
    app = RoutlyApp()
    app.add_middleware(CustomHeaderMiddleware)

    @app.get("/hello")
    def hello(request):
        return "Hello World"

    req = Request.blank("/hello")
    res = req.get_response(app)
    assert res.status_code == 200
    assert res.headers["X-Custom-Header"] == "Routly"


def test_middleware_short_circuit_process_request():
    app = RoutlyApp()
    app.add_middleware(BlockMiddleware)

    @app.get("/blocked")
    def blocked_view(request):
        return "Should not reach here"

    @app.get("/allowed")
    def allowed_view(request):
        return "Allowed"

    req_blocked = Request.blank("/blocked")
    res_blocked = req_blocked.get_response(app)
    assert res_blocked.status_code == 403
    assert res_blocked.text == "Forbidden"

    req_allowed = Request.blank("/allowed")
    res_allowed = req_allowed.get_response(app)
    assert res_allowed.status_code == 200
    assert res_allowed.text == "Allowed"


def test_middleware_reversed_response_order():
    app = RoutlyApp()
    app.add_middleware(OrderTrackerMiddlewareA)
    app.add_middleware(OrderTrackerMiddlewareB)

    @app.get("/order")
    def order_view(request):
        return "OK"

    req = Request.blank("/order")
    res = req.get_response(app)
    assert res.headers["X-Order"] == "BA"


def test_middleware_loaded_from_settings():
    from routly.conf import settings

    orig_middleware = settings.MIDDLEWARE
    try:
        settings.MIDDLEWARE = ["tests.test_middleware.CustomHeaderMiddleware"]
        app = RoutlyApp()

        @app.get("/test-settings")
        def view(request):
            return "OK"

        req = Request.blank("/test-settings")
        res = req.get_response(app)
        assert res.headers["X-Custom-Header"] == "Routly"
    finally:
        settings.MIDDLEWARE = orig_middleware
