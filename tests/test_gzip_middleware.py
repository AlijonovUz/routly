import gzip
from webob import Request
from routly import FileResponse, RoutlyApp, StreamingResponse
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


def test_gzip_skips_streaming_and_file_responses(tmp_path):
    app = RoutlyApp()
    app.add_middleware(GZipMiddleware)

    large_payload = ("Routly Stream " * 100).encode("utf-8")
    consumed_chunks = []

    def generate():
        for i in range(0, len(large_payload), 64):
            chunk = large_payload[i : i + 64]
            consumed_chunks.append(chunk)
            yield chunk

    sample_file = tmp_path / "big.txt"
    sample_file.write_bytes(large_payload)

    @app.get("/stream")
    def stream_handler(request):
        return StreamingResponse(generate(), content_type="text/plain")

    @app.get("/file")
    def file_handler(request):
        return FileResponse(sample_file)

    stream_req = Request.blank("/stream", headers={"Accept-Encoding": "gzip"})
    stream_res = stream_req.get_response(app)

    assert stream_res.status_code == 200
    assert "Content-Encoding" not in stream_res.headers
    assert len(consumed_chunks) == 0
    assert stream_res.body == large_payload
    assert len(consumed_chunks) > 1

    file_req = Request.blank("/file", headers={"Accept-Encoding": "gzip"})
    file_res = file_req.get_response(app)

    assert file_res.status_code == 200
    assert "Content-Encoding" not in file_res.headers
    assert file_res.body == large_payload


def test_gzip_skips_head_and_204():
    from routly.conf import settings

    orig_min = getattr(settings, "GZIP_MIN_LENGTH", 200)
    try:
        settings.GZIP_MIN_LENGTH = 0
        app = RoutlyApp()
        app.add_middleware(GZipMiddleware)

        @app.get("/api/big")
        def big_view(request):
            return "Routly Compressed Data " * 50

        @app.delete("/api/item")
        def del_view(request):
            return None, 204

        head_res = Request.blank(
            "/api/big", method="HEAD", headers={"Accept-Encoding": "gzip"}
        ).get_response(app)
        assert head_res.status_code == 200
        assert "Content-Encoding" not in head_res.headers

        del_res = Request.blank(
            "/api/item", method="DELETE", headers={"Accept-Encoding": "gzip"}
        ).get_response(app)
        assert del_res.status_code == 204
        assert "Content-Encoding" not in del_res.headers
    finally:
        settings.GZIP_MIN_LENGTH = orig_min
