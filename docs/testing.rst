Testing Applications
====================

Routly provides a built-in, zero-dependency WSGI ``TestClient`` in ``routly.testing`` so you can write fast integration tests without launching a live HTTP server.

Basic Usage
-----------

Wrap your ``RoutlyApp`` instance with ``TestClient`` and invoke ``get``, ``post``, ``put``, ``patch``, ``delete``, ``options``, or ``head``:

.. code-block:: python

   from routly import Request, RoutlyApp
   from routly.testing import TestClient

   app = RoutlyApp()

   @app.get("/api/items")
   def list_items(request: Request) -> list:
       return [{"id": 1, "title": "Learn Routly"}]

   @app.post("/api/items")
   def create_item(request: Request) -> tuple:
       return {"created": request.json}, 201

   def test_items_api():
       client = TestClient(app)

       res = client.get("/api/items")
       assert res.status_code == 200
       assert res.json == [{"id": 1, "title": "Learn Routly"}]

       created = client.post("/api/items", json={"title": "Write tests"})
       assert created.status_code == 201

Query Parameters, Forms & Headers
---------------------------------

- Pass query parameters with ``params={"page": 2}``.
- Send JSON payloads with ``json={...}``.
- Send HTML form payloads with ``data={"username": "admin"}`` (``application/x-www-form-urlencoded``).
- Send multipart file uploads with ``files={"avatar": ("photo.png", b"...", "image/png")}`` (optionally combined with ``data={...}``).
- Set default headers on ``TestClient(app, headers={"Authorization": "Bearer ..."})`` or pass per-request ``headers={...}``.

Persistent Cookie Jar & Sessions
--------------------------------

``TestClient`` maintains a cookie jar across requests automatically, making authentication and ``SessionMiddleware`` flows seamless:

.. code-block:: python

   client.post("/login", data={"username": "ali", "password": "secret"})
   dashboard = client.get("/dashboard")
   assert dashboard.status_code == 200

   client.clear_cookies()

Following Redirects
-------------------

Pass ``follow_redirects=True`` to follow ``301``, ``302``, ``303``, ``307``, and ``308`` redirect responses automatically:

.. code-block:: python

   res = client.post("/login", data={"username": "ali"}, follow_redirects=True)
   assert res.status_code == 200

Lifecycle Hooks Support
-----------------------

Use ``TestClient`` as a Python context manager to run ``@app.on_startup`` on entry and ``@app.on_shutdown`` on exit:

.. code-block:: python

   def test_with_lifecycle():
       with TestClient(app) as client:
           res = client.get("/")
           assert res.status_code == 200
