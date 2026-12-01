from webob import Request
from routly import RoutlyApp


def test_app_get_and_post_on_same_path(app, client):
    @app.get("/items")
    def list_items(request):
        return {"items": ["item1", "item2"]}

    @app.post("/items")
    def create_item(request):
        return {"created": True}, 201

    res_get = client.get("/items")
    assert res_get.status_code == 200
    assert res_get.json == {"items": ["item1", "item2"]}

    res_post = client.post("/items", body={"name": "new"})
    assert res_post.status_code == 201
    assert res_post.json == {"created": True}


def test_app_all_http_methods(app, client):
    @app.put("/users/{id}")
    def update_user(request, id):
        return f"Updated {id}"

    @app.patch("/users/{id}")
    def patch_user(request, id):
        return f"Patched {id}"

    @app.delete("/users/{id}")
    def delete_user(request, id):
        return "Deleted", 204

    assert client.put("/users/10").text == "Updated 10"
    assert client.patch("/users/10").text == "Patched 10"
    res_del = client.delete("/users/10")
    assert res_del.status_code == 204


def test_app_405_method_not_allowed(app, client):
    @app.get("/read-only")
    def read_only(request):
        return "Read only"

    res = client.post("/read-only")
    assert res.status_code == 405
    assert "Method Not Allowed" in res.text


def test_app_404_not_found(app, client):
    res = client.get("/nonexistent-route")
    assert res.status_code == 404
    assert "Not Found" in res.text


def test_app_template_rendering(tmp_path, client):
    from routly.conf import settings

    orig_templates = settings.TEMPLATES
    try:
        settings.TEMPLATES = [{"DIRS": [tmp_path]}]
        tpl = tmp_path / "index.html"
        tpl.write_text("<html><body>Salom, {{ user }}</body></html>", encoding="utf-8")

        custom_app = RoutlyApp()

        @custom_app.get("/home")
        def home_view(request):
            return custom_app.template("index.html", context={"user": "Alijonov"})

        req = Request.blank("/home")
        res = req.get_response(custom_app)
        assert res.status_code == 200
        assert "Salom, Alijonov" in res.text
        assert res.content_type == "text/html"
    finally:
        settings.TEMPLATES = orig_templates


def test_app_wsgi_standard_call(app):
    @app.get("/wsgi-test")
    def wsgi_handler(request):
        return "WSGI OK"

    req = Request.blank("/wsgi-test")
    started = {}

    def start_response(status, headers, exc_info=None):
        started["status"] = status
        started["headers"] = headers

    body = app(req.environ, start_response)
    raw_text = b"".join(body).decode("utf-8")

    assert "200 OK" in started["status"]
    assert raw_text == "WSGI OK"


def test_app_serves_static_files(tmp_path):
    from routly.conf import settings

    static_file = tmp_path / "style.css"
    static_file.write_text("body { color: blue; }", encoding="utf-8")

    orig_root = getattr(settings, "STATIC_ROOT", None)
    orig_url = getattr(settings, "STATIC_URL", "/static/")
    try:
        settings.STATIC_ROOT = tmp_path
        settings.STATIC_URL = "/static/"
        static_app = RoutlyApp()

        req = Request.blank("/static/style.css")
        res = req.get_response(static_app)
        assert res.status_code == 200
        assert "body { color: blue; }" in res.text
    finally:
        settings.STATIC_ROOT = orig_root
        settings.STATIC_URL = orig_url


def test_app_debug_mode_exception(app, client):
    from routly.conf import settings

    orig_debug = settings.DEBUG
    try:
        settings.DEBUG = True

        @app.get("/error")
        def error_view(request):
            raise ValueError("Something went wrong")

        res = client.get("/error")
        assert res.status_code == 500
        assert "ValueError" in res.text
        assert "Something went wrong" in res.text

        settings.DEBUG = False
        res_prod = client.get("/error")
        assert res_prod.status_code == 500
        assert res_prod.text == "Internal Server Error"
    finally:
        settings.DEBUG = orig_debug


def test_app_debug_mode_404_and_405(app, client):
    from routly.conf import settings

    orig_debug = settings.DEBUG
    try:
        settings.DEBUG = True

        @app.get("/only-get")
        def only_get(request):
            return "OK"

        res_404 = client.get("/not-found")
        assert res_404.status_code == 404
        assert "Page Not Found" in res_404.text

        res_405 = client.post("/only-get")
        assert res_405.status_code == 405
        assert "Method Not Allowed" in res_405.text
    finally:
        settings.DEBUG = orig_debug


def test_app_custom_status_error_handlers(app, client):
    @app.error_handler(404)
    def custom_404(request, exc):
        return "Custom 404 Page"

    @app.error_handler(405)
    def custom_405(request, exc):
        return {"error": "custom_method_not_allowed"}, 405

    @app.get("/ping")
    def ping(request):
        return "pong"

    res_404 = client.get("/does-not-exist")
    assert res_404.status_code == 404
    assert res_404.text == "Custom 404 Page"

    res_405 = client.post("/ping")
    assert res_405.status_code == 405
    assert res_405.json == {"error": "custom_method_not_allowed"}


def test_app_custom_exception_class_error_handler(app, client):
    class CustomDomainError(Exception):
        pass

    @app.error_handler(ZeroDivisionError)
    def handle_zero_div(request, exc):
        return {"error": "division_by_zero"}, 400

    @app.error_handler(500)
    def handle_500(request, exc):
        return {"error": "handled_500"}, 500

    @app.get("/zero")
    def zero_view(request):
        return 1 / 0

    @app.get("/domain-err")
    def domain_err_view(request):
        raise CustomDomainError("boom")

    res_zero = client.get("/zero")
    assert res_zero.status_code == 400
    assert res_zero.json == {"error": "division_by_zero"}

    res_500 = client.get("/domain-err")
    assert res_500.status_code == 500
    assert res_500.json == {"error": "handled_500"}


def test_app_lifecycle_startup_and_shutdown_hooks():
    import atexit

    lifecycle_app = RoutlyApp()
    events = []

    @lifecycle_app.on_startup
    def connect_db():
        events.append("startup_1")

    @lifecycle_app.on_startup()
    def warm_cache():
        events.append("startup_2")

    @lifecycle_app.on_shutdown
    def close_db():
        events.append("shutdown_1")

    @lifecycle_app.get("/ok")
    def ok_view(request):
        return "ok"

    try:
        lifecycle_app.shutdown()
        assert events == []

        res1 = Request.blank("/ok").get_response(lifecycle_app)
        res2 = Request.blank("/ok").get_response(lifecycle_app)
        assert res1.status_code == 200
        assert res2.status_code == 200
        assert events == ["startup_1", "startup_2"]

        lifecycle_app.shutdown()
        lifecycle_app.shutdown()
        assert events == ["startup_1", "startup_2", "shutdown_1"]
    finally:
        atexit.unregister(lifecycle_app.shutdown)
