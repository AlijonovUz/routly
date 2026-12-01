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
