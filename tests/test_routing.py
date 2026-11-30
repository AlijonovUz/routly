import pytest
from routly.routing.route import Route
from routly.routing.router import Router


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
