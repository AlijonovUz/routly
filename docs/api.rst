REST API Development
====================

Routly makes building REST APIs seamless with automated serialization, status codes, and built-in HTTP exception handling.

Automatic JSON Serialization
----------------------------

When a view function returns a Python ``dict`` or ``list``, Routly automatically serializes it to JSON and sets the ``Content-Type: application/json`` header:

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
       payload = request.json or {}
       new_product = {"id": 103, **payload}
       return new_product, 201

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
   * - ``TooManyRequests``
     - ``429``
     - Client exceeded the configured rate limit
   * - ``InternalServerError``
     - ``500``
     - Unhandled server error

Content Negotiation
-------------------

When an exception occurs:

- If the client sent ``Accept: application/json`` or requested an ``/api/...`` path, Routly responds with a structured JSON error object:

  .. code-block:: json

     {
       "error": {
         "code": 404,
         "message": "Product not found."
       }
     }

- If the client is a browser in ``DEBUG = True`` mode, Routly presents an interactive dark-mode debugger screen powered by Tailwind CSS.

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

