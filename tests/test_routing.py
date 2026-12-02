import uuid

import pytest
from webob import Request

from routly import Router, RoutlyApp, redirect
from routly.exceptions import Forbidden, Unauthorized
from routly.routing.route import Route
from routly.routing.router import Router
from routly.testing import TestClient


def test_route_match_path():
    route = Route("/users/{user_id}/posts/{post_id}", lambda req: None)

    params = route.match_path("/users/12/posts/99")
    assert params == {"user_id": "12", "post_id": "99"}
    assert route.match_path("/other/path") is None


def test_route_match_with_method():
    route = Route("/items", lambda req: None, method="POST")

    assert route.match("/items", "POST") == {}
    assert route.match("/items", "post") == {}
    assert route.match("/items", "GET") is None


def test_router_duplicate_route_same_method():
    router = Router()
    router.add_route("/test", lambda r: "1", method="GET")

    with pytest.raises(AssertionError, match="Duplicate route"):
        router.add_route("/test", lambda r: "2", method="GET")


def test_router_same_path_different_methods():
    router = Router()
    router.add_route("/test", lambda r: "get", method="GET")
    router.add_route("/test", lambda r: "post", method="POST")

    assert len(router.routes) == 2


def test_router_method_decorators():
    router = Router()

    @router.get("/get")
    def handle_get(req):
        pass

    @router.post("/post")
    def handle_post(req):
        pass

    @router.put("/put")
    def handle_put(req):
        pass

    @router.patch("/patch")
    def handle_patch(req):
        pass

    @router.delete("/delete")
    def handle_delete(req):
        pass

    methods = [r.method for r in router.routes]
    assert methods == ["GET", "POST", "PUT", "PATCH", "DELETE"]


def test_router_resolve():
    router = Router()
    router.add_route("/api/resource", lambda r: "ok", method="POST")

    handler, kwargs, error = router.resolve("/api/resource", "POST")
    assert handler is not None
    assert error is None

    handler, kwargs, error = router.resolve("/api/resource", "GET")
    assert handler is None
    assert error == 405

    handler, kwargs, error = router.resolve("/unknown", "GET")
    assert handler is None
    assert error == 404


def test_route_int_converter():
    route = Route("/users/{id:int}", lambda req: None)

    params = route.match_path("/users/42")
    assert params == {"id": 42}
    assert isinstance(params["id"], int)
    assert route.match_path("/users/abc") is None
    assert route.match_path("/users/12.5") is None


def test_route_float_converter():
    route = Route("/price/{amount:float}", lambda req: None)

    assert route.match_path("/price/19.99") == {"amount": 19.99}
    assert route.match_path("/price/10") == {"amount": 10.0}
    assert isinstance(route.match_path("/price/10")["amount"], float)
    assert route.match_path("/price/free") is None


def test_route_slug_and_str_converters():
    slug_route = Route("/posts/{slug:slug}", lambda req: None)
    assert slug_route.match_path("/posts/my-first_post-2026") == {
        "slug": "my-first_post-2026"
    }
    assert slug_route.match_path("/posts/invalid.slug") is None

    str_route = Route("/hello/{name}", lambda req: None)
    assert str_route.match_path("/hello/abdulbosit") == {"name": "abdulbosit"}
    assert str_route.match_path("/hello/a/b") is None


def test_route_uuid_converter():
    uid = uuid.uuid4()
    route = Route("/items/{uid:uuid}", lambda req: None)

    params = route.match_path(f"/items/{uid}")
    assert params == {"uid": uid}
    assert isinstance(params["uid"], uuid.UUID)
    assert route.match_path("/items/not-a-uuid") is None


def test_route_path_converter():
    route = Route("/files/{filepath:path}", lambda req: None)

    assert route.match_path("/files/css/app/styles.css") == {
        "filepath": "css/app/styles.css"
    }
    assert route.match_path("/files/") is None


def test_route_multiple_typed_params_with_trailing_literal():
    route = Route("/users/{id:int}/posts/{slug:slug}/comments", lambda req: None)

    assert route.match_path("/users/7/posts/hello-world/comments") == {
        "id": 7,
        "slug": "hello-world",
    }
    assert route.match_path("/users/7/posts/hello-world/likes") is None


def test_route_escapes_literal_dots():
    route = Route("/api/v1.0/status", lambda req: None)

    assert route.match_path("/api/v1.0/status") == {}
    assert route.match_path("/api/v1X0/status") is None


def test_route_unknown_converter_raises_value_error():
    with pytest.raises(ValueError, match="Unknown converter"):
        Route("/items/{flag:bool}", lambda req: None)


def test_app_typed_route_end_to_end():
    app = RoutlyApp()

    @app.get("/orders/{order_id:int}")
    def get_order(request, order_id):
        return {"order_id": order_id, "type": type(order_id).__name__}

    res_ok = Request.blank("/orders/105").get_response(app)
    assert res_ok.status_code == 200
    assert res_ok.json == {"order_id": 105, "type": "int"}

    res_not_found = Request.blank("/orders/abc").get_response(app)
    assert res_not_found.status_code == 404


def test_router_with_prefix_normalizes_paths():
    router = Router(prefix="users/")

    @router.get("")
    def list_users(request):
        return []

    @router.get("/")
    def list_users_slash(request):
        return []

    @router.get("/{user_id:int}")
    def get_user(request, user_id):
        return {"id": user_id}

    paths = [route.path for route in router.routes]
    assert paths == ["/users", "/users/", "/users/{user_id:int}"]


def test_app_include_router_mounts_routes():
    app = RoutlyApp()
    users_router = Router(prefix="/users")

    @users_router.get("")
    def list_users(request):
        return {"users": ["ali", "vali"]}

    @users_router.get("/{user_id:int}")
    def get_user(request, user_id):
        return {"user_id": user_id}

    app.include_router(users_router, prefix="/api/v1/")

    res_list = Request.blank("/api/v1/users").get_response(app)
    assert res_list.status_code == 200
    assert res_list.json == {"users": ["ali", "vali"]}

    res_item = Request.blank("/api/v1/users/42").get_response(app)
    assert res_item.status_code == 200
    assert res_item.json == {"user_id": 42}


def test_include_nested_routers():
    app = RoutlyApp()
    api_router = Router(prefix="/api")
    items_router = Router(prefix="/items")

    @items_router.get("")
    def list_items(request):
        return ["book"]

    api_router.include_router(items_router, prefix="/v1")
    app.include_router(api_router)

    res = Request.blank("/api/v1/items").get_response(app)
    assert res.status_code == 200
    assert res.json == ["book"]


def test_include_router_duplicate_route_raises():
    app = RoutlyApp()
    sub_router = Router(prefix="/items")

    @app.get("/api/items")
    def existing_handler(request):
        return "existing"

    @sub_router.get("")
    def duplicate_handler(request):
        return "duplicate"

    with pytest.raises(AssertionError, match="Duplicate route"):
        app.include_router(sub_router, prefix="/api")


def test_include_router_self_inclusion_raises():
    router = Router(prefix="/api")

    with pytest.raises(ValueError, match="Cannot include a router into itself"):
        router.include_router(router)


def test_router_route_decorator_supports_multiple_methods():
    app = RoutlyApp()

    @app.route("/profile", methods=["GET", "POST"])
    def profile(request):
        return {"method": request.method}

    @app.route("/single-str", methods="DELETE")
    def single_str(request):
        return "deleted"

    @app.route("/legacy-list", method=["PUT", "PATCH"])
    def legacy_list(request):
        return request.method

    assert Request.blank("/profile", method="GET").get_response(app).json == {
        "method": "GET"
    }
    assert Request.blank("/profile", method="POST").get_response(app).json == {
        "method": "POST"
    }
    assert (
        Request.blank("/profile", method="DELETE").get_response(app).status_code == 405
    )
    assert (
        Request.blank("/single-str", method="DELETE").get_response(app).text
        == "deleted"
    )
    assert Request.blank("/legacy-list", method="PUT").get_response(app).text == "PUT"
    assert (
        Request.blank("/legacy-list", method="PATCH").get_response(app).text == "PATCH"
    )


def test_router_dependencies_guard_blocks_and_allows():
    from routly.testing import TestClient

    def require_token(request):
        if request.headers.get("X-API-Key") != "secret":
            raise Unauthorized("Missing API key")

    app = RoutlyApp()
    admin_router = Router(prefix="/admin", dependencies=[require_token])

    @admin_router.get("/stats")
    def stats(request):
        return {"users": 10}

    app.include_router(admin_router)
    client = TestClient(app)

    res_denied = client.get("/admin/stats", headers={"Accept": "application/json"})
    assert res_denied.status_code == 401

    res_ok = client.get(
        "/admin/stats",
        headers={"Accept": "application/json", "X-API-Key": "secret"},
    )
    assert res_ok.status_code == 200
    assert res_ok.json == {"users": 10}
    assert app.routes[0].handler.__name__ == "stats"


def test_route_guard_early_response_and_execution_order():
    from routly.testing import TestClient

    events = []

    def outer_guard(request):
        events.append("outer")

    def inner_guard(request):
        events.append("inner")

    def route_guard(request):
        events.append("route")
        if request.GET.get("redirect") == "1":
            return redirect("/login")
        if request.GET.get("block") == "1":
            raise Forbidden("Blocked")

    app = RoutlyApp()
    sub_router = Router(prefix="/items", dependencies=[inner_guard])

    @sub_router.get("/{item_id:int}", dependencies=[route_guard])
    def get_item(request, item_id):
        events.append("handler")
        return {"item_id": item_id}

    app.include_router(sub_router, prefix="/api", dependencies=[outer_guard])
    client = TestClient(app)

    res_ok = client.get("/api/items/5")
    assert res_ok.status_code == 200
    assert res_ok.json == {"item_id": 5}
    assert events == ["outer", "inner", "route", "handler"]

    events.clear()
    res_redir = client.get("/api/items/5", params={"redirect": "1"})
    assert res_redir.status_code == 302
    assert res_redir.location.endswith("/login")
    assert events == ["outer", "inner", "route"]

    events.clear()
    res_block = client.get(
        "/api/items/5",
        params={"block": "1"},
        headers={"Accept": "application/json"},
    )
    assert res_block.status_code == 403
    assert events == ["outer", "inner", "route"]


def test_head_fallback_and_405_allow_header():
    app = RoutlyApp()

    @app.get("/api/ping")
    def ping(request):
        return {"pong": True}

    @app.post("/api/ping")
    def post_ping(request):
        return {"created": True}, 201

    client = TestClient(app)

    head_res = client.head("/api/ping")
    assert head_res.status_code == 200
    assert head_res.content_type == "application/json"
    assert int(head_res.headers["Content-Length"]) > 0
    assert head_res.body == b""

    res_405 = client.delete("/api/ping")
    assert res_405.status_code == 405
    allow_header = res_405.headers.get("Allow", "")
    assert "GET" in allow_header
    assert "HEAD" in allow_header
    assert "POST" in allow_header
