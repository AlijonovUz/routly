Routing & Views
===============

Routly provides an intuitive routing engine that matches incoming HTTP request paths and dispatches them to designated view handlers.

Route Decorators
----------------

The primary way to register routes is using the HTTP verb decorators on your ``RoutlyApp`` instance:

.. code-block:: python

   from routly import RoutlyApp, Request

   app = RoutlyApp()

   @app.get("/users")
   def get_users(request: Request) -> str:
       return "List of users"

   @app.post("/users")
   def create_user(request: Request) -> str:
       return "Create user"

   @app.put("/users/{id}")
   def update_user(request: Request, id: str) -> str:
       return f"Update user {id}"

   @app.patch("/users/{id}")
   def partial_update_user(request: Request, id: str) -> str:
       return f"Patch user {id}"

   @app.delete("/users/{id}")
   def delete_user(request: Request, id: str) -> str:
       return f"Delete user {id}"

.. _multi-method-routes:

Multi-Method Routes
~~~~~~~~~~~~~~~~~~~

You can also use the general ``@app.route`` decorator to handle multiple methods within a single view function:

.. code-block:: python

   @app.route("/profile", methods=["GET", "POST"])
   def profile(request: Request) -> str:
       if request.method == "POST":
           return "Saved profile"
       return "View profile"

Dynamic Path Parameters
-----------------------

Parameters enclosed in curly braces ``{param_name}`` in the path pattern are automatically parsed and passed as keyword arguments to the view function:

.. code-block:: python

   @app.get("/posts/{slug}")
   def show_post(request: Request, slug: str) -> str:
       return f"Displaying article: {slug}"

   @app.get("/categories/{category_id}/items/{item_id}")
   def show_item(request: Request, category_id: str, item_id: str) -> str:
       return f"Category: {category_id}, Item: {item_id}"

.. _typed-path-converters:

Typed Path Converters
~~~~~~~~~~~~~~~~~~~~~

You can attach a converter type using ``{param_name:converter}``. Routly validates incoming paths against the converter pattern and passes the converted Python value directly to your handler (returning ``404`` if the segment does not match):

.. code-block:: python

   import uuid

   @app.get("/users/{user_id:int}")
   def get_user(request: Request, user_id: int) -> dict:
       return {"id": user_id}

   @app.get("/products/{price:float}")
   def filter_price(request: Request, price: float) -> dict:
       return {"price": price}

   @app.get("/items/{item_id:uuid}")
   def get_item(request: Request, item_id: uuid.UUID) -> dict:
       return {"uuid": str(item_id)}

   @app.get("/files/{filepath:path}")
   def read_file(request: Request, filepath: str) -> dict:
       return {"path": filepath}

Supported converters:

.. list-table::
   :header-rows: 1
   :widths: 18 22 60

   * - Converter
     - Python Type
     - Matching Behavior
   * - ``str`` (default)
     - ``str``
     - Matches any non-empty text excluding ``/``
   * - ``int``
     - ``int``
     - Matches non-negative integers (``[0-9]+``)
   * - ``float``
     - ``float``
     - Matches integers and decimal numbers
   * - ``slug``
     - ``str``
     - Matches ASCII letters, digits, ``_``, and ``-``
   * - ``uuid``
     - ``uuid.UUID``
     - Matches canonical UUID strings
   * - ``path``
     - ``str``
     - Matches multi-segment paths including ``/``

Request Object
--------------

Every view handler receives a ``request`` instance as its first argument (a subclass of WebOb's standard ``Request``):

- ``request.method``: The HTTP method in uppercase (``GET``, ``POST``, ``PUT``, etc.).
- ``request.path``: The request URL path (e.g. ``/api/items``).
- ``request.GET``: Dictionary-like access to query parameters (``?page=2``).
- ``request.POST``: Dictionary-like access to URL-encoded form data.
- ``request.json``: Automatically parsed JSON payload from the request body.
- ``request.cookies``: Client cookies.
- ``request.session``: Tamper-proof signed session dictionary (when ``SessionMiddleware`` is enabled).
- ``request.csrf_token``: Active CSRF token (when ``CsrfMiddleware`` is enabled).

Redirections
------------

Use the built-in ``redirect`` helper to send HTTP redirect responses:

.. code-block:: python

   from routly import Response, redirect

   @app.get("/old-url")
   def old_page(request: Request) -> Response:
       return redirect("/new-url", status_code=301)

.. _modular-routers:

Modular Routers
---------------

For larger applications, organize routes into separate ``Router`` modules with an optional ``prefix`` and mount them onto your main ``RoutlyApp`` using ``include_router``:

.. code-block:: python

   from routly import Request, Router, RoutlyApp

   users_router = Router(prefix="/users")

   @users_router.get("")
   def list_users(request: Request) -> list:
       return [{"id": 1, "name": "Abdulbosit"}]

   @users_router.get("/{user_id:int}")
   def get_user(request: Request, user_id: int) -> dict:
       return {"id": user_id}

   app = RoutlyApp()
   app.include_router(users_router, prefix="/api/v1")

In the example above, ``list_users`` is served at ``GET /api/v1/users`` and ``get_user`` is served at ``GET /api/v1/users/{user_id:int}``. Routers can also be nested inside other routers.

.. _application-lifecycle-hooks:

Application Lifecycle Hooks
---------------------------

Use ``@app.on_startup`` and ``@app.on_shutdown`` to initialize and clean up shared resources such as database connection pools or caches:

.. code-block:: python

   @app.on_startup
   def init_resources() -> None:
       print("Connecting to database...")

   @app.on_shutdown
   def close_resources() -> None:
       print("Closing database connections...")

