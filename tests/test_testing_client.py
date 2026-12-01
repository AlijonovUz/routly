import atexit
import pytest

from routly import RoutlyApp, redirect
from routly.middleware import SessionMiddleware
from routly.testing import TestClient


def test_testclient_query_params_json_and_form_data():
    app = RoutlyApp()

    @app.get("/search")
    def search(request):
        return {"q": request.GET.get("q"), "page": request.GET.get("page")}

    @app.post("/json")
    def handle_json(request):
        return {"received": request.json}, 201

    @app.post("/form")
    def handle_form(request):
        return {"username": request.POST.get("username")}

    client = TestClient(app)

    res_search = client.get("/search?sort=asc", params={"q": "routly", "page": "2"})
    assert res_search.status_code == 200
    assert res_search.json == {"q": "routly", "page": "2"}

    res_json = client.post("/json", json={"name": "Routly"})
    assert res_json.status_code == 201
    assert res_json.json == {"received": {"name": "Routly"}}

    res_form = client.post("/form", data={"username": "abdulbosit"})
    assert res_form.status_code == 200
    assert res_form.json == {"username": "abdulbosit"}


def test_testclient_persistent_cookie_jar_with_session():
    app = RoutlyApp()
    app.add_middleware(SessionMiddleware)

    @app.post("/login")
    def login(request):
        request.session["user"] = "ali"
        return {"logged_in": True}

    @app.get("/me")
    def me(request):
        return {"user": request.session.get("user")}

    @app.post("/logout")
    def logout(request):
        request.session.clear()
        return {"logged_out": True}

    client = TestClient(app)

    assert client.post("/login").status_code == 200
    assert "session" in client.cookies

    assert client.get("/me").json == {"user": "ali"}

    assert client.post("/logout").status_code == 200
    assert "session" not in client.cookies
    assert client.get("/me").json == {"user": None}

    res_override = client.get("/headers-check", cookies={"theme": "dark"})
    assert res_override.status_code == 404

    client.cookies["foo"] = "bar"
    client.clear_cookies()
    assert client.cookies == {}


def test_testclient_headers_and_all_http_methods():
    app = RoutlyApp()

    @app.route(
        "/echo", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"]
    )
    def echo(request):
        return {
            "method": request.method,
            "auth": request.headers.get("Authorization"),
            "custom": request.headers.get("X-Custom"),
        }

    client = TestClient(app, headers={"Authorization": "Bearer token123"})

    for verb in ("get", "post", "put", "patch", "delete", "options"):
        res = getattr(client, verb)("/echo", headers={"X-Custom": "yes"})
        assert res.status_code == 200
        assert res.json == {
            "method": verb.upper(),
            "auth": "Bearer token123",
            "custom": "yes",
        }

    res_head = client.head("/echo")
    assert res_head.status_code == 200


def test_testclient_follow_redirects_and_loop_guard():
    app = RoutlyApp()

    @app.post("/submit")
    def submit(request):
        return redirect("/done")

    @app.get("/done")
    def done(request):
        return {"method": request.method, "done": True}

    @app.post("/preserve")
    def preserve(request):
        return redirect("/target", status_code=307)

    @app.post("/target")
    def target(request):
        return {"method": request.method, "data": request.json}

    @app.get("/loop-a")
    def loop_a(request):
        return redirect("/loop-b")

    @app.get("/loop-b")
    def loop_b(request):
        return redirect("/loop-a")

    client = TestClient(app)

    res_no_follow = client.post("/submit", json={"x": 1})
    assert res_no_follow.status_code == 302

    res_follow = client.post("/submit", json={"x": 1}, follow_redirects=True)
    assert res_follow.status_code == 200
    assert res_follow.json == {"method": "GET", "done": True}

    res_307 = client.post("/preserve", json={"keep": True}, follow_redirects=True)
    assert res_307.status_code == 200
    assert res_307.json == {"method": "POST", "data": {"keep": True}}

    with pytest.raises(RuntimeError, match="Exceeded maximum redirects"):
        client.get("/loop-a", follow_redirects=True, max_redirects=3)


def test_testclient_context_manager_runs_lifecycle_hooks():
    app = RoutlyApp()
    events = []

    @app.on_startup
    def on_start():
        events.append("started")

    @app.on_shutdown
    def on_stop():
        events.append("stopped")

    @app.get("/status")
    def status(request):
        return {"events": list(events)}

    try:
        with TestClient(app) as client:
            res = client.get("/status")
            assert res.status_code == 200
            assert res.json == {"events": ["started"]}

        assert events == ["started", "stopped"]
    finally:
        atexit.unregister(app.shutdown)


def test_testclient_unsupported_payload_raises_type_error():
    app = RoutlyApp()
    client = TestClient(app)

    with pytest.raises(TypeError, match="Unsupported request payload type"):
        client.post("/bad", body=12345)
