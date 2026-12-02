from pathlib import Path
import pytest
from routly import FileResponse, Request, Response, RoutlyApp, StreamingResponse
from routly.http import build_response, redirect
from routly.testing import TestClient


def test_custom_request_and_response_instances():
    req = Request.blank("/test")
    assert isinstance(req, Request)

    res = Response()
    assert isinstance(res, Response)


def test_build_response_with_string():
    res = build_response("Salom Dunyo")
    assert res.status_code == 200
    assert res.text == "Salom Dunyo"
    assert res.content_type == "text/plain"


def test_build_response_with_html():
    res = build_response("<html><body><h1>Sarlavha</h1></body></html>")
    assert res.status_code == 200
    assert res.content_type == "text/html"


def test_build_response_with_json_dict():
    data = {"status": "success", "count": 10}
    res = build_response(data)
    assert res.status_code == 200
    assert res.json == data
    assert res.content_type == "application/json"


def test_build_response_with_json_list():
    data = [1, 2, 3]
    res = build_response(data)
    assert res.status_code == 200
    assert res.json == data
    assert res.content_type == "application/json"


def test_build_response_with_tuple():
    res = build_response(("Xatolik yuz berdi", 400))
    assert res.status_code == 400
    assert res.text == "Xatolik yuz berdi"


def test_build_response_with_existing_response():
    original = Response("Maxsus", status=201, headers={"X-Header": "Test"})
    res = build_response(original)
    assert res is original


def test_build_response_with_none():
    res = build_response(None)
    assert res.status_code == 200
    assert res.body == b""


def test_redirect_helper():
    res = redirect("/dashboard", status_code=303)
    assert res.status_code == 303
    assert res.location == "/dashboard"


def test_streaming_response_with_str_and_bytes():
    def generate():
        yield "salom "
        yield b"routly"

    app = RoutlyApp()

    @app.get("/stream")
    def stream_view(request: Request):
        return StreamingResponse(
            generate(),
            status_code=206,
            content_type="text/event-stream",
            headers={"X-Stream": "yes"},
        )

    client = TestClient(app)
    res = client.get("/stream")

    assert res.status_code == 206
    assert res.content_type == "text/event-stream"
    assert res.headers["X-Stream"] == "yes"
    assert res.body == b"salom routly"


def test_file_response_streams_chunks_and_detects_mime(tmp_path: Path):
    sample_file = tmp_path / "payload.json"
    sample_file.write_text('{"ok": true, "items": [1, 2, 3]}', encoding="utf-8")

    app = RoutlyApp()

    @app.get("/file")
    def file_view(request: Request):
        return FileResponse(sample_file, chunk_size=5)

    client = TestClient(app)
    res = client.get("/file")

    assert res.status_code == 200
    assert res.content_type == "application/json"
    assert res.headers["Content-Length"] == str(sample_file.stat().st_size)
    assert "Content-Disposition" not in res.headers
    assert res.json == {"ok": True, "items": [1, 2, 3]}


def test_file_response_attachment_and_sanitization(tmp_path: Path):
    sample_file = tmp_path / "data.bin"
    sample_file.write_bytes(b"\x00\x01\x02")

    res = FileResponse(
        str(sample_file),
        filename='../../secret"file\r\n.txt',
        as_attachment=True,
    )
    assert res.content_type == "application/octet-stream"
    assert res.headers["Content-Disposition"] == 'attachment; filename="secretfile.txt"'
    assert res.body == b"\x00\x01\x02"

    inline_res = FileResponse(sample_file, filename="preview.bin", as_attachment=False)
    assert inline_res.headers["Content-Disposition"] == 'inline; filename="preview.bin"'

    caller_headers = {"Content-Disposition": 'inline; filename="custom.bin"'}
    custom_res = FileResponse(
        sample_file,
        as_attachment=True,
        headers=caller_headers,
    )
    assert custom_res.headers["Content-Disposition"] == 'inline; filename="custom.bin"'
    assert caller_headers == {"Content-Disposition": 'inline; filename="custom.bin"'}


def test_file_response_validation_errors(tmp_path: Path):
    missing = tmp_path / "missing.txt"
    with pytest.raises(FileNotFoundError):
        FileResponse(missing)

    with pytest.raises(FileNotFoundError):
        FileResponse(tmp_path)

    real_file = tmp_path / "valid.txt"
    real_file.write_text("ok", encoding="utf-8")
    with pytest.raises(ValueError):
        FileResponse(real_file, chunk_size=0)


def test_request_get_json_variants():
    from routly.exceptions import BadRequest

    valid_req = Request.blank(
        "/api/items",
        method="POST",
        body=b'{"name": "laptop"}',
        content_type="application/json",
    )
    assert valid_req.get_json() == {"name": "laptop"}

    empty_req = Request.blank("/api/items", method="POST")
    with pytest.raises(BadRequest):
        empty_req.get_json()
    assert empty_req.get_json(default={}) == {}
    assert empty_req.get_json(default=None) is None
    assert empty_req.get_json(silent=True) is None

    bad_req = Request.blank(
        "/api/items",
        method="POST",
        body=b"{not-json",
        content_type="application/json",
    )
    with pytest.raises(BadRequest):
        bad_req.get_json()
    with pytest.raises(BadRequest):
        bad_req.get_json(default={})
    assert bad_req.get_json(silent=True) is None
    assert bad_req.get_json(default={}, silent=True) == {}

    app = RoutlyApp()

    @app.post("/api/items")
    def create_item(request: Request):
        return request.get_json()

    client = TestClient(app)
    res_bad = client.post(
        "/api/items",
        body=b"{invalid",
        content_type="application/json",
    )
    assert res_bad.status_code == 400
    assert res_bad.content_type == "application/json"
    assert res_bad.json["message"] == "Invalid JSON payload."


def test_build_response_three_tuple_and_stdlib_json_types(tmp_path: Path):
    from datetime import date, datetime
    from decimal import Decimal
    from enum import Enum
    import uuid

    class Color(str, Enum):
        RED = "red"

    uid = uuid.UUID("12345678-1234-5678-1234-567812345678")
    payload = {
        "id": uid,
        "created_at": datetime(2026, 12, 2, 12, 0, 0),
        "day": date(2026, 12, 2),
        "price": Decimal("19.95"),
        "color": Color.RED,
        "path": tmp_path / "doc.pdf",
    }

    res = build_response((payload, 201, {"X-Request-Id": "req-99"}))
    assert res.status_code == 201
    assert res.content_type == "application/json"
    assert res.headers["X-Request-Id"] == "req-99"
    assert res.json == {
        "id": "12345678-1234-5678-1234-567812345678",
        "created_at": "2026-12-02T12:00:00",
        "day": "2026-12-02",
        "price": 19.95,
        "color": "red",
        "path": str(tmp_path / "doc.pdf"),
    }

    with pytest.raises(ValueError):
        build_response(("too", 200, {}, "extra"))
