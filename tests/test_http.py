from routly.http import Request, Response, build_response, redirect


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
