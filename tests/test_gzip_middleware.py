import gzip
from webob import Request
from routly import RoutlyApp
from routly.middleware.gzip import GZipMiddleware


def test_gzip_compresses_large_response():
    app = RoutlyApp()
    app.add_middleware(GZipMiddleware)

    large_text = "Routly Framework " * 200

    @app.get("/large")
    def large_handler(request):
        return large_text

    req = Request.blank("/large", headers={"Accept-Encoding": "gzip, deflate"})
    res = req.get_response(app)

    assert res.status_code == 200
    assert res.headers.get("Content-Encoding") == "gzip"
    assert "Accept-Encoding" in res.headers.get("Vary", "")
    assert len(res.body) < len(large_text.encode("utf-8"))

    decompressed = gzip.decompress(res.body).decode("utf-8")
    assert decompressed == large_text


def test_gzip_skips_without_accept_encoding():
    app = RoutlyApp()
    app.add_middleware(GZipMiddleware)

    large_text = "Routly Framework " * 200

    @app.get("/large-raw")
    def large_raw(request):
        return large_text

    req = Request.blank("/large-raw")
    res = req.get_response(app)

    assert res.status_code == 200
    assert "Content-Encoding" not in res.headers
    assert res.text == large_text


def test_gzip_skips_small_payload():
    app = RoutlyApp()
    app.add_middleware(GZipMiddleware)

    small_text = "tiny"

    @app.get("/small")
    def small_handler(request):
        return small_text

    req = Request.blank("/small", headers={"Accept-Encoding": "gzip"})
    res = req.get_response(app)

    assert res.status_code == 200
    assert "Content-Encoding" not in res.headers
    assert res.text == small_text
