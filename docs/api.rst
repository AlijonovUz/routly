REST API Development
====================

Routly makes building REST APIs seamless with automated serialization, status codes, and built-in HTTP exception handling.

Automatic JSON Serialization
----------------------------

When a view function returns a Python ``dict`` or ``list``, Routly automatically serializes it to JSON (converting ``UUID``, ``datetime``, ``date``, ``time``, ``Decimal``, ``Enum``, ``Path``, and ``set`` values automatically) and sets the ``Content-Type: application/json`` header:

.. code-block:: python

   @app.get("/api/products")
   def get_products(request: Request) -> list:
       return [
           {"id": 101, "name": "Laptop", "price": 999.99},
           {"id": 102, "name": "Mouse", "price": 29.99},
       ]

Returning Custom Status Codes
-----------------------------

To specify a custom HTTP status code alongside your payload, return a tuple containing ``(data, status_code)``:

.. code-block:: python

   @app.post("/api/products")
   def create_product(request: Request) -> tuple:
       payload = request.get_json()
       new_product = {"id": 103, **payload}
       return new_product, 201

Use ``request.get_json(default=..., silent=...)`` for safe JSON parsing: omitting arguments raises ``BadRequest`` (``400``) on empty or malformed JSON bodies instead of a ``500`` error.

You can also return custom headers as the third element: ``(data, status_code, headers)``.

HTTP Exceptions & Abort
-----------------------

Routly includes a comprehensive set of HTTP exceptions located in ``routly.exceptions``:

.. code-block:: python

   from routly.exceptions import BadRequest, Unauthorized, Forbidden, NotFound, abort

   @app.get("/api/products/{id}")
   def get_product(request: Request, id: str) -> dict:
       if not id.isdigit():
           raise BadRequest("Product ID must be numeric.")

       if id != "101":
           raise NotFound("Product not found.")

       return {"id": int(id), "name": "Laptop"}

Alternatively, use the ``abort`` helper function:

.. code-block:: python

   @app.delete("/api/products/{id}")
   def delete_product(request: Request, id: str) -> dict:
       if not request.session.get("is_admin"):
           abort(403, "Administrator privileges required.")
       return {"deleted": True}

Available Exceptions
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Exception
     - Status Code
     - Description
   * - ``BadRequest``
     - ``400``
     - Invalid payload or parameter syntax
   * - ``Unauthorized``
     - ``401``
     - Missing authentication credentials
   * - ``Forbidden``
     - ``403``
     - Authenticated user lacks permission
   * - ``NotFound``
     - ``404``
     - Requested resource does not exist
   * - ``MethodNotAllowed``
     - ``405``
     - HTTP verb is not permitted for this route
   * - ``UnprocessableEntity``
     - ``422``
     - Validated payload could not be processed
   * - ``TooManyRequests``
     - ``429``
     - Client exceeded the configured rate limit
   * - ``InternalServerError``
     - ``500``
     - Unhandled server error

Content Negotiation
-------------------

When an exception occurs:

- If the client sends ``Accept: application/json`` / ``Content-Type: application/json``, requests a path under ``API_PREFIXES`` (default ``["/api/"]``), or ``ERROR_FORMAT = "json"`` is configured, Routly responds with a flat structured JSON error object (even when ``DEBUG = False``):

  .. code-block:: json

     {
       "error": "Page Not Found",
       "message": "Product not found.",
       "status_code": 404
     }

- If ``ERROR_FORMAT = "html"``, Routly skips JSON formatting and always renders the debug page (when ``DEBUG = True``) or plain error response (when ``DEBUG = False``).
- Otherwise, in ``DEBUG = True`` mode Routly presents an interactive dark-mode debugger screen powered by Tailwind CSS, and in ``DEBUG = False`` mode it returns a clean plain error response without internal details.

.. _custom-error-handlers:

Custom Error Handlers
---------------------

Register custom handlers for specific HTTP status codes or Python exception classes using ``@app.error_handler(...)``:

.. code-block:: python

   @app.error_handler(404)
   def not_found_page(request: Request, exc: Exception):
       return app.template("404.html"), 404

   @app.error_handler(ZeroDivisionError)
   def division_error(request: Request, exc: ZeroDivisionError):
       return {"error": "Cannot divide by zero"}, 400

