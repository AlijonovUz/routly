Welcome to Routly
=================

**Routly** is a modern, lightweight, and modular Python microframework designed for crafting high-performance **Web Applications & REST APIs**.

Built on standard WSGI foundations with zero unnecessary overhead, Routly combines clean routing, automated content negotiation, enterprise-grade middleware security, and an interactive developer experience.

.. admonition:: What's New in v0.2.0
   :class: note

   - :doc:`Command-Line Interface <cli>` — Scaffold starter projects, run the auto-reloading dev server, inspect routes, and generate secret keys.
   - :ref:`Typed Path Converters <typed-path-converters>` — Built-in integer, float, slug, UUID, path, and string URL converters with compiled regex matching.
   - :ref:`Modular Routers <modular-routers>` — Group endpoints with URL prefixes and mount routers across modules.
   - :ref:`Multi-Method Routes <multi-method-routes>` — Bind multiple HTTP methods to a single route handler.
   - :ref:`Custom Error Handlers <custom-error-handlers>` — Register custom responses for HTTP status codes or Python exceptions.
   - :ref:`Lifecycle Hooks <application-lifecycle-hooks>` — Run setup and cleanup callbacks when the application starts or shuts down.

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
   settings
   deployment
   reference
   releases
