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

``media('path')``
~~~~~~~~~~~~~~~~~

Resolves uploaded media file URLs configured under ``MEDIA_URL``:

.. code-block:: html

   <img src="{{ media('avatars/user.png') }}" alt="User Avatar" />

Static Assets with WhiteNoise
-----------------------------

Configure your static asset directory in ``settings.py``:

.. code-block:: python

   STATIC_URL = "/static/"
   STATIC_ROOT = BASE_DIR / "static"

Routly automatically wraps the WSGI runtime with WhiteNoise, efficiently serving CSS, JavaScript, fonts, and images with caching headers and GZip/Brotli support.

.. _media-uploads:

Uploaded Media Files (``MEDIA_URL`` & ``MEDIA_ROOT``)
-----------------------------------------------------

Unlike startup-cached static assets, user-uploaded files (such as profile avatars or attachments) change dynamically while the server is running. Configure ``MEDIA_URL`` and ``MEDIA_ROOT`` in ``settings.py``:

.. code-block:: python

   MEDIA_URL = "/media/"
   MEDIA_ROOT = BASE_DIR / "media"

In HTML forms that upload files, include ``enctype="multipart/form-data"`` alongside ``{{ csrf_input() }}``:

.. code-block:: html

   <form method="POST" action="/profile/avatar" enctype="multipart/form-data">
     {{ csrf_input() }}
     <input type="file" name="avatar" accept="image/*" required />
     <button type="submit">Upload</button>
   </form>

Handle incoming uploads cleanly using ``request.files`` (or ``request.get_files("photos")`` for multi-file inputs) and ``UploadedFile`` (``.filename``, ``.content_type``, ``.size``, ``.read()``, ``.save()``). Routly automatically serves saved files from ``MEDIA_ROOT`` under ``MEDIA_URL`` via ``FileResponse`` with path-traversal protection:

.. code-block:: python

   @app.post("/profile/avatar")
   def upload_avatar(request: Request) -> dict:
       avatar = request.files.get("avatar")
       if avatar is None:
           return {"error": "No file uploaded"}, 400

       avatar.save(BASE_DIR / "media" / "avatars" / avatar.filename)
       return {"url": f"/media/avatars/{avatar.filename}"}

Render the uploaded image in Jinja2 templates using ``{{ media(...) }}``:

.. code-block:: html

   <img src="{{ media('avatars/' + user.avatar) }}" alt="User Avatar" />
