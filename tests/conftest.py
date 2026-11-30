import pytest
from webob import Request
from routly import RoutlyApp


@pytest.fixture
def app():
    return RoutlyApp()


@pytest.fixture
def client(app):
    class TestClient:
        def request(
            self, path, method="GET", body=None, content_type="application/json"
        ):
            kwargs = {"method": method}
            if body is not None:
                if isinstance(body, (dict, list)):
                    import json

                    kwargs["body"] = json.dumps(body).encode("utf-8")
                    kwargs["content_type"] = content_type
                elif isinstance(body, str):
                    kwargs["body"] = body.encode("utf-8")
                    kwargs["content_type"] = "text/plain"
                elif isinstance(body, bytes):
                    kwargs["body"] = body
                    kwargs["content_type"] = content_type

            req = Request.blank(path, **kwargs)
            return req.get_response(app)

        def get(self, path):
            return self.request(path, method="GET")

        def post(self, path, body=None):
            return self.request(path, method="POST", body=body)

        def put(self, path, body=None):
            return self.request(path, method="PUT", body=body)

        def patch(self, path, body=None):
            return self.request(path, method="PATCH", body=body)

        def delete(self, path):
            return self.request(path, method="DELETE")

    return TestClient()
