Release Notes
=============

Explore what changed across Routly releases. Click any feature title to jump directly to its guide.

v0.3.0
------

New Features
~~~~~~~~~~~~

- :ref:`Logging Middleware <logging-middleware>` — Formatted single-line request logs with optional ANSI colors, millisecond timing, client IP detection, and automatic ``wsgiref`` duplicate-log suppression during ``routly runserver``.
- :ref:`Rate Limiting <rate-limit-middleware>` — Thread-safe ``SlidingWindowLimiter`` via ``RateLimitMiddleware`` and endpoint-level ``@rate_limit`` decorator with ``RATE_LIMIT_SCOPE``, ``RATE_LIMIT_EXEMPT_PATHS``, ``X-RateLimit-*`` headers, and ``TooManyRequests`` (``429``).
- :doc:`TestClient <testing>` — Dedicated in-process WSGI test client supporting persistent cookies, ``params``/``json``/``data``/``body``, ``follow_redirects``, and context-managed startup/shutdown hooks.
- :ref:`Route Guards & Auth Decorators <route-guards>` — Router-level and endpoint-level ``dependencies=[...]`` short-circuiting paired with dual-mode ``routly.decorators`` guards (``is_authenticated``, ``login_required``, ``require_role``, ``require_permissions``, ``require_api_key``, ``require_https``).
- :ref:`Streaming & File Responses <streaming-and-file-responses>` — Memory-efficient ``StreamingResponse`` and ``FileResponse`` with automatic MIME detection, safe ``Content-Disposition`` headers, and ``is_streaming`` protection in ``GZipMiddleware``.
- :ref:`Uploaded Media Files <media-uploads>` — Multipart ``request.files`` / ``UploadedFile`` helpers (``.save()``, ``.read()``, ``.size``), dynamic ``MEDIA_URL`` / ``MEDIA_ROOT`` file serving, ``{{ media(...) }}`` Jinja2 helper, and ``files=`` support in ``TestClient``.
- Added ``UnprocessableEntity`` (``422``) HTTP exception and header forwarding support on ``HttpException`` responses.

Improvements
~~~~~~~~~~~~

- Unified FBV access control decorators and router dependency guards under ``routly.decorators``.
- Added ``get_client_ip`` helper in ``routly.utils.http`` for proxy-aware IP extraction.

v0.2.0
------

New Features
~~~~~~~~~~~~

- :doc:`Command-Line Interface <cli>` — Project scaffolding, auto-reloading development server, route table inspector, and secret key generator.
- :ref:`Typed Path Converters <typed-path-converters>` — Built-in string, integer, float, slug, UUID, and multi-segment path converters compiled via Python regular expressions.
- :ref:`Modular Routers <modular-routers>` — Group routes under shared URL prefixes and mount routers cleanly into the main application or inside other routers.
- :ref:`Multi-Method Routes <multi-method-routes>` — Register multiple HTTP verbs on a single handler using the unified route decorator.
- :ref:`Custom Error Handlers <custom-error-handlers>` — Bind custom views to HTTP status codes or Python exception classes.
- :ref:`Application Lifecycle Hooks <application-lifecycle-hooks>` — Thread-safe startup and shutdown callbacks integrated across WSGI servers and the CLI.

Improvements
~~~~~~~~~~~~

- Removed the external ``parse`` dependency in favor of native compiled regex routing with strict slash isolation.
- Improved :doc:`Settings Reference <settings>` auto-discovery across CLI commands and environment variables.

v0.1.2
------

- Switched documentation to Sphinx with the Furo theme and Read the Docs integration.
- Added automated :doc:`API Reference <reference>` generation from package docstrings.
- Exposed package version metadata at the package root.

v0.1.1
------

- Added the MIT License and enriched package metadata for PyPI.
- Streamlined the repository overview and linked the example showcase application.

v0.1.0
------

- Initial public release of the Routly WSGI microframework.
- Added core :doc:`Routing & Views <routing>` and :doc:`REST API Development <api>` JSON responses.
- Added the built-in :doc:`Middleware & Security <middleware>` stack: Security, CSRF, Session, CORS, GZip, and Process Time.
- Added :doc:`Templates & Static Files <templates>` with Jinja2 helpers and WhiteNoise delivery.
- Added :doc:`Deployment & Production <deployment>` guides and the Tailwind CSS dark-mode debugger.
