from pathlib import Path
import pytest

from routly import Request, RoutlyApp, UploadedFile
from routly.conf import settings
from routly.decorators import login_required
from routly.middleware.gzip import GZipMiddleware
from routly.templating.helpers import DEFAULT_HELPERS, media
from routly.testing import TestClient


def test_uploaded_file_upload_save_and_sanitization(tmp_path: Path):
    app = RoutlyApp()

    @app.post("/upload")
    def upload_handler(request: Request):
        avatar = request.files.get("avatar")
        if avatar is None:
            return {"error": "No file"}, 400

        assert isinstance(avatar, UploadedFile)
        initial_size = avatar.size
        first_chunk = avatar.read(5)
        avatar.seek(0)
        full_bytes = avatar.read()
        saved_dir_path = avatar.save(tmp_path / "avatars" / "", chunk_size=4)
        saved_file_path = avatar.save(tmp_path / "custom" / "named.png")

        return {
            "filename": avatar.filename,
            "content_type": avatar.content_type,
            "size": initial_size,
            "first_chunk": first_chunk.decode("utf-8"),
            "full": full_bytes.decode("utf-8"),
            "title": request.POST.get("title"),
            "saved_dir": str(saved_dir_path),
            "saved_file": str(saved_file_path),
        }

    client = TestClient(app)
    res = client.post(
        "/upload",
        data={"title": "Profile Pic"},
        files={
            "avatar": (
                r'../../fakepath\evil"pic.png',
                b"hello-image-bytes",
                "image/png",
            )
        },
    )

    assert res.status_code == 200
    body = res.json
    assert body["filename"] == "evilpic.png"
    assert body["content_type"] == "image/png"
    assert body["size"] == len(b"hello-image-bytes")
    assert body["first_chunk"] == "hello"
    assert body["full"] == "hello-image-bytes"
    assert body["title"] == "Profile Pic"
    assert Path(body["saved_dir"]).read_bytes() == b"hello-image-bytes"
    assert Path(body["saved_file"]).read_bytes() == b"hello-image-bytes"


def test_request_get_files_multiple_and_non_multipart():
    app = RoutlyApp()

    @app.post("/gallery")
    def gallery(request: Request):
        photos = request.get_files("photos")
        return {
            "count": len(photos),
            "names": [item.filename for item in photos],
        }

    @app.post("/json-only")
    def json_only(request: Request):
        return {"files_count": len(request.files)}

    client = TestClient(app)

    multi_res = client.post(
        "/gallery",
        files=[
            ("photos", ("one.jpg", b"111")),
            ("photos", ("two.jpg", b"222")),
        ],
    )
    assert multi_res.status_code == 200
    assert multi_res.json == {"count": 2, "names": ["one.jpg", "two.jpg"]}

    non_mp_res = client.post("/json-only", json={"a": 1})
    assert non_mp_res.status_code == 200
    assert non_mp_res.json == {"files_count": 0}


def test_uploaded_file_invalid_chunk_size(tmp_path: Path):
    req = Request.blank("/upload", POST={"doc": ("doc.txt", b"abc")})
    uploaded = req.files["doc"]
    with pytest.raises(ValueError):
        uploaded.save(tmp_path / "doc.txt", chunk_size=0)


def test_media_serving_upload_to_download_and_security(tmp_path: Path):
    media_root = tmp_path / "media"
    media_root.mkdir()
    outside_secret = tmp_path / "secret.txt"
    outside_secret.write_text("TOP SECRET", encoding="utf-8")

    orig_media_root = settings.MEDIA_ROOT
    orig_media_url = settings.MEDIA_URL
    settings.MEDIA_ROOT = media_root
    settings.MEDIA_URL = "/media/"

    try:
        app = RoutlyApp()
        app.add_middleware(GZipMiddleware)

        @app.post("/upload")
        def upload(request: Request):
            doc = request.files["doc"]
            saved = doc.save(media_root / "docs" / doc.filename)
            return {"url": media(f"docs/{saved.name}")}

        @app.get("/media/private/{file_path:path}")
        @login_required
        def private_media(request: Request, file_path: str):
            return {"file": file_path}

        client = TestClient(app)

        upload_res = client.post(
            "/upload",
            files={
                "doc": ("report.txt", ("Routly Media Content " * 50).encode("utf-8"))
            },
        )
        assert upload_res.status_code == 200
        media_url = upload_res.json["url"]
        assert media_url == "/media/docs/report.txt"

        fetch_res = client.get(media_url, headers={"Accept-Encoding": "gzip"})
        assert fetch_res.status_code == 200
        assert fetch_res.content_type == "text/plain"
        assert "Content-Encoding" not in fetch_res.headers
        assert fetch_res.text == "Routly Media Content " * 50

        head_res = client.head(media_url)
        assert head_res.status_code == 200
        assert int(head_res.headers["Content-Length"]) == len(
            ("Routly Media Content " * 50).encode("utf-8")
        )

        traversal_res = client.get("/media/%2e%2e/secret.txt")
        assert traversal_res.status_code == 404

        missing_res = client.get("/media/docs/nonexistent.txt")
        assert missing_res.status_code == 404

        protected_res = client.get("/media/private/contract.pdf")
        assert protected_res.status_code in (302, 401)
    finally:
        settings.MEDIA_ROOT = orig_media_root
        settings.MEDIA_URL = orig_media_url


def test_media_template_helper():
    orig_media_url = settings.MEDIA_URL
    try:
        settings.MEDIA_URL = "/uploads"
        assert DEFAULT_HELPERS["media"] is media
        assert media("/avatars/ali.png") == "/uploads/avatars/ali.png"
        assert media("docs/cv.pdf") == "/uploads/docs/cv.pdf"
    finally:
        settings.MEDIA_URL = orig_media_url
