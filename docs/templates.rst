Templates & Static Files
========================

Routly integrates Jinja2 for server-rendered HTML templates and WhiteNoise for production-ready static asset delivery.

Configuring Templates
---------------------

Define template directory locations in ``settings.py``:

.. code-block:: python

   from pathlib import Path

   BASE_DIR = Path(__file__).resolve().parent

   TEMPLATES = [
       {
           "DIRS": [BASE_DIR / "templates"],
       }
   ]

Rendering Templates
-------------------

Render templates using the ``app.template()`` helper:

.. code-block:: python

   @app.get("/")
   def home(request: Request) -> str:
       context = {"username": "Abdulbosit", "title": "Home Page"}
       return app.template("index.html", context)

Built-In Template Helpers
-------------------------

Routly automatically registers essential template helper functions inside Jinja2:

``csrf_input()``
~~~~~~~~~~~~~~~~

Renders a hidden HTML ``<input>`` tag containing the active CSRF token:

.. code-block:: html

   <form method="POST" action="/submit">
     {{ csrf_input() }}
     <input type="text" name="name" required />
     <button type="submit">Submit</button>
   </form>

Output:

.. code-block:: html

   <input type="hidden" name="csrf_token" value="..." />

``csrf_token()``
~~~~~~~~~~~~~~~~

Returns the raw CSRF token string for JavaScript AJAX calls:

.. code-block:: html

   <script>
     const token = "{{ csrf_token() }}";
   </script>

``static('path')``
~~~~~~~~~~~~~~~~~~

Resolves static file URLs configured under ``STATIC_URL``:

.. code-block:: html

   <link rel="stylesheet" href="{{ static('css/style.css') }}" />
   <img src="{{ static('images/logo.png') }}" alt="Logo" />

Static Assets with WhiteNoise
-----------------------------

Configure your static asset directory in ``settings.py``:

.. code-block:: python

   STATIC_URL = "/static/"
   STATIC_ROOT = BASE_DIR / "static"

Routly automatically wraps the WSGI runtime with WhiteNoise, efficiently serving CSS, JavaScript, fonts, and images with caching headers and GZip/Brotli support.
