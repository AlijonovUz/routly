Command-Line Interface (CLI)
============================

Routly ships with a zero-dependency command-line interface (``routly``) to scaffold new projects, inspect registered routes, generate cryptographic secret keys, and run the development server with auto-reloading.

You can invoke the CLI directly via ``routly`` or as a Python module using ``python -m routly``.

Creating a Project
------------------

Use ``routly create`` to scaffold a ready-to-run Routly project structure:

.. code-block:: bash

   routly create myproject

To initialize the project directly inside your current directory (without creating a new subfolder):

.. code-block:: bash

   routly create .

Omitting the argument also defaults to the current directory (``routly create``).

Generated Structure
~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   myproject/
   ├── main.py
   ├── settings.py
   ├── templates/
   │   └── index.html
   ├── static/
   │   └── css/
   │       └── styles.css
   └── .gitignore

- ``main.py``: Starter ``RoutlyApp`` with ``/`` and ``/api/health`` endpoints.
- ``settings.py``: Annotated configuration with middleware pipeline, template loader, static and media paths (``STATIC_URL``/``STATIC_ROOT``, ``MEDIA_URL``/``MEDIA_ROOT``), documentation links, and a freshly generated random ``SECRET_KEY``.
- ``templates/index.html``: Dark-mode welcome page with live ``/api/health`` testing.
- ``static/css/styles.css``: Stylesheet linked via ``{{ static('css/styles.css') }}`` and served by WhiteNoise.

Running the Development Server
------------------------------

Start the built-in WSGI development server from your project directory:

.. code-block:: bash

   routly runserver

By default, ``runserver`` loads ``main:app`` and listens on ``127.0.0.1:8000``. You can customize the target, host, port, and enable automatic file reloading:

.. code-block:: bash

   routly runserver example.main:app --host 0.0.0.0 --port 8080 --reload

Options:

- ``target``: WSGI application import path in ``module:attr`` format (default: ``main:app``).
- ``--host``: Network address to bind (default: ``127.0.0.1``).
- ``--port``: TCP port number (default: ``8000``).
- ``--reload``: Watches ``.py``, ``.html``, and ``.css`` files and restarts the server automatically upon changes.

Inspecting Routes
-----------------

Print a formatted table of every registered HTTP method, path pattern, and handler function:

.. code-block:: bash

   routly routes main:app

Example output:

.. code-block:: text

   METHOD  PATH         HANDLER
   ------  -----------  -----------
   GET     /            main.index
   GET     /api/health  main.health

Generating a Secret Key
-----------------------

Generate a high-entropy URL-safe cryptographic key for production ``SECRET_KEY`` settings:

.. code-block:: bash

   routly secretkey

Interactive Shell
-----------------

Launch an interactive Python REPL with ``app``, ``settings``, ``Request``, and ``TestClient`` preloaded (running startup and shutdown lifecycle hooks automatically):

.. code-block:: bash

   routly shell
   routly shell example.main:app

Checking Version
----------------

Display the installed Routly version:

.. code-block:: bash

   routly --version
