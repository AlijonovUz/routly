Welcome to Routly
=================

**Routly** is a modern, lightweight, and modular Python microframework designed for crafting high-performance **Web Applications & REST APIs**.

Built on standard WSGI foundations with zero unnecessary overhead, Routly combines clean routing, automated content negotiation, enterprise-grade middleware security, and an interactive developer experience.

Key Highlights
--------------

- **Fast & Intuitive Routing:** Expressive decorators (``@app.get``, ``@app.post``, etc.) and dynamic URL path parameters (``/users/{id}``).
- **First-Class REST APIs:** Native serialization for Python dictionaries and lists directly to ``application/json``, with status code tuples (``return {"success": True}, 201``).
- **Batteries-Included Middleware Onion:** Built-in protection against CSRF, clickjacking, MIME sniffing, host header attacks, plus HMAC-SHA256 signed session cookies and on-the-fly GZip compression.
- **Tailwind CSS Dark-Mode Debugger:** Adaptive error screens with formatted tracebacks, request header inspection, and one-click clipboard copying.
- **Jinja2 Templating & WhiteNoise Assets:** Template inheritance, security helpers (``csrf_input``), and high-performance static file serving out of the box.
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

Create a minimal application in ``main.py``:

.. code-block:: python

   from routly import RoutlyApp, Request

   app = RoutlyApp()

   @app.get("/")
   def home(request: Request) -> str:
       return "<h1>Welcome to Routly!</h1>"

   @app.get("/hello/{name}")
   def greet(request: Request, name: str) -> str:
       return f"Hello, {name}!"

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

Run the server:

.. code-block:: bash

   python main.py

Open ``http://127.0.0.1:8000`` in your web browser or test the API endpoints using ``curl``:

.. code-block:: bash

   curl http://127.0.0.1:8000/api/items

.. toctree::
   :maxdepth: 2
   :caption: Documentation

   routing
   api
   middleware
   templates
   settings
   deployment
   reference
