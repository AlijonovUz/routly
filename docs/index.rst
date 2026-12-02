Welcome to Routly
=================

**Routly** is a modern, lightweight, and modular Python microframework designed for crafting high-performance **Web Applications & REST APIs**.

Built on standard WSGI foundations with zero unnecessary overhead, Routly combines clean routing, automated content negotiation, enterprise-grade middleware security, and an interactive developer experience.

.. admonition:: What's New in v0.3.1
   :class: note

   - **REST API & Security Hardening (v0.3.1)** — Automatic JSON errors for ``API_PREFIXES`` / ``ERROR_FORMAT = "json"``, ``CSRF_EXEMPT_PATHS`` & ``@csrf_exempt``, ``request.get_json()``, 3-tuple ``(data, status, headers)`` responses, automatic ``UUID``/``datetime``/``Enum`` JSON encoding, implicit ``HEAD`` support & ``405 Allow`` headers, ``CORS_EXPOSE_HEADERS``, bare ``@require_api_key``, Jinja2 XSS autoescaping, and per-request context cleanup.
   - :ref:`Logging Middleware <logging-middleware>` — Single-line structured console access logs with ANSI status colors and automatic ``wsgiref`` deduplication.
   - :ref:`Rate Limiting <rate-limit-middleware>` — Thread-safe sliding-window ``RateLimitMiddleware`` and ``@rate_limit`` decorator with ``TooManyRequests`` (``429``) and ``Retry-After`` headers.
   - :doc:`Built-in TestClient <testing>` — Framework-native HTTP test client with persistent cookie jars, JSON/form/query helpers, redirect following, and lifecycle context management.
   - :ref:`Route Guards & Auth Decorators <route-guards>` — Dual-mode guards and FBV decorators (``is_authenticated``, ``login_required``, ``require_role``, ``require_permissions``, ``require_api_key``, ``require_https``) attachable to routers or endpoints via ``dependencies=[...]``.
   - :ref:`Streaming & File Responses <streaming-and-file-responses>` — Lazy chunked ``StreamingResponse`` and ``FileResponse`` with automatic MIME detection, ``Content-Disposition`` sanitization, and ``GZipMiddleware`` stream protection.
   - :ref:`Uploaded Media Files <media-uploads>` — Safe multipart ``request.files`` / ``UploadedFile`` uploads, ``TestClient(..., files=...)``, ``MEDIA_URL`` / ``MEDIA_ROOT`` dynamic serving, and the ``{{ media(...) }}`` template helper.

   Explore full details in :doc:`releases`.

Key Highlights
--------------

- **Fast & Intuitive Routing:** Expressive decorators, typed URL parameters, and modular router mounting.
- **First-Class REST APIs:** Native serialization for Python dictionaries and lists to JSON, plus custom status code tuples.
- **Batteries-Included Middleware Onion:** Built-in protection against CSRF, clickjacking, MIME sniffing, host header attacks, plus signed session cookies and GZip compression.
- **Built-In CLI Tooling:** Create projects, generate secret keys, inspect routes, and develop with live auto-reloading.
- **Tailwind CSS Dark-Mode Debugger:** Adaptive error screens with formatted tracebacks, request header inspection, and one-click clipboard copying.
- **Jinja2 Templating & WhiteNoise Assets:** Template inheritance, security helpers, and high-performance static file serving out of the box.
- **Production WSGI Compliant:** Runs seamlessly with Gunicorn, uWSGI, Waitress, or any WSGI-compatible application server.

Installation
------------

Routly is available as an open-source package on PyPI. Install it using ``pip``:

.. code-block:: bash

   pip install routly

To install with development and testing dependencies:

.. code-block:: bash

   pip install "routly[dev]"

Quickstart
----------

Scaffold a starter project in seconds using the CLI:

.. code-block:: bash

   routly create myproject
   cd myproject
   routly runserver --reload

Or create a minimal application manually in ``main.py``:

.. code-block:: python

   from routly import RoutlyApp, Request

   app = RoutlyApp()

   @app.get("/")
   def home(request: Request) -> str:
       return "<h1>Welcome to Routly!</h1>"

   @app.get("/users/{user_id:int}")
   def get_user(request: Request, user_id: int) -> dict:
       return {"id": user_id, "name": "Abdulbosit"}

   @app.get("/api/items")
   def list_items(request: Request) -> list:
       return [
           {"id": 1, "title": "Explore Routly", "done": True},
           {"id": 2, "title": "Build a REST API", "done": False},
       ]

   @app.post("/api/items")
   def create_item(request: Request) -> tuple:
       payload = request.json or {}
       return {"status": "created", "item": payload}, 201

   if __name__ == "__main__":
       from wsgiref.simple_server import make_server

       print("Server running at http://127.0.0.1:8000")
       with make_server("127.0.0.1", 8000, app) as server:
           server.serve_forever()

Open ``http://127.0.0.1:8000`` in your web browser or test the API endpoints using ``curl``:

.. code-block:: bash

   curl http://127.0.0.1:8000/api/items

.. toctree::
   :maxdepth: 2
   :caption: Documentation

   cli
   routing
   api
   middleware
   templates
   testing
   settings
   deployment
   reference
   releases
