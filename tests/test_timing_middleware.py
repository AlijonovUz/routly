import time
from webob import Request
from routly import RoutlyApp
from routly.middleware.timing import ProcessTimeMiddleware


def test_process_time_middleware_header_added():
    app = RoutlyApp()
    app.add_middleware(ProcessTimeMiddleware)

    @app.get("/timed")
    def timed_handler(request):
        time.sleep(0.01)
        return "done"

    req = Request.blank("/timed")
    res = req.get_response(app)

    assert res.status_code == 200
    assert "X-Process-Time" in res.headers
    val = res.headers.get("X-Process-Time")
    assert val.endswith("s")
    assert float(val[:-1]) >= 0.005
