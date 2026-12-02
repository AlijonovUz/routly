Middleware & Security
=====================

Routly uses an onion-style middleware pipeline. Incoming requests pass through each middleware from top to bottom, and responses travel back through each middleware from bottom to top.

Configuring Middleware
----------------------

Enable and order middleware in your ``settings.py`` file:

.. code-block:: python

   MIDDLEWARE = [
       "routly.middleware.logging.LoggingMiddleware",
       "routly.middleware.timing.ProcessTimeMiddleware",
       "routly.middleware.gzip.GZipMiddleware",
       "routly.middleware.security.SecurityMiddleware",
       "routly.middleware.cors.CorsMiddleware",
       "routly.middleware.ratelimit.RateLimitMiddleware",
       "routly.middleware.session.SessionMiddleware",
       "routly.middleware.csrf.CsrfMiddleware",
   ]

Built-In Middlewares
--------------------

1. SecurityMiddleware
~~~~~~~~~~~~~~~~~~~~~

Protects your application from common web attacks:

- **Host Header Validation:** Enforces ``ALLOWED_HOSTS`` to prevent HTTP Host header poisoning.
- **X-Frame-Options:** Prevents clickjacking by disallowing your site from being embedded in ``<iframe>`` tags (``DENY`` or ``SAMEORIGIN``).
- **X-Content-Type-Options:** Enforces ``nosniff`` to avoid MIME-type sniffing vulnerabilities.
- **Referrer-Policy:** Controls ``Referer`` header transmission to third parties.
- **HSTS:** Optionally emits ``Strict-Transport-Security`` when ``SECURE_HSTS_SECONDS`` is configured.

2. CsrfMiddleware
~~~~~~~~~~~~~~~~~

Protects forms and endpoints from Cross-Site Request Forgery (CSRF) using the Double Submit Cookie pattern:

- Generates a secure CSRF token and sets it in an HTTP cookie (defaults to ``csrftoken`` via ``CSRF_COOKIE_NAME``).
- Automatically verifies the token on unsafe methods (``POST``, ``PUT``, ``PATCH``, ``DELETE``) using constant-time comparison.
- Tokens can be transmitted via HTML form input (``csrf_token``) or custom header (``X-CSRFToken``).
- Exempt stateless webhooks or token-authenticated API endpoints globally via ``CSRF_EXEMPT_PATHS = ["/webhooks/*", "/api/*"]``, or selectively via ``@csrf_exempt`` / ``dependencies=[csrf_exempt]`` from ``routly.decorators``.

3. SessionMiddleware
~~~~~~~~~~~~~~~~~~~~

Provides tamper-proof, client-side session state using HMAC-SHA256 cryptographically signed cookies:

- Transparently accessible via ``request.session``.
- Modifications to ``request.session`` are automatically signed using ``SECRET_KEY`` and saved to the cookie upon response completion.
- Set ``SESSION_STORE = "routly.stores.RedisSessionStore"`` (with ``REDIS_URL``) to store large sessions server-side in Redis while keeping only an HMAC-signed session ID in the cookie.
- Clearing the session (``request.session.clear()``) automatically deletes the session cookie (and removes server-side store entries if active).

.. code-block:: python

   @app.get("/login")
   def login(request: Request) -> str:
       request.session["user_id"] = 42
       return "Logged in"

   @app.get("/profile")
   def profile(request: Request) -> str:
       user_id = request.session.get("user_id")
       return f"User ID: {user_id}"

4. CorsMiddleware
~~~~~~~~~~~~~~~~~

Handles Cross-Origin Resource Sharing for decoupled frontends (React, Vue, mobile apps):

- Intercepts preflight ``OPTIONS`` requests and returns allowable methods and headers.
- Supports origins whitelisting (``CORS_ALLOWED_ORIGINS``), credential cookies (``CORS_ALLOWED_CREDENTIALS``), custom exposed headers (``CORS_EXPOSE_HEADERS``), and the ``Vary: Origin`` header.

5. GZipMiddleware
~~~~~~~~~~~~~~~~~

Compresses response payloads on the fly for clients that send ``Accept-Encoding: gzip``:

- Only compresses responses with body sizes exceeding ``GZIP_MIN_LENGTH`` (default ``200`` bytes).
- Automatically skips ``StreamingResponse`` and ``FileResponse`` payloads so large streams are never buffered in memory.

6. ProcessTimeMiddleware
~~~~~~~~~~~~~~~~~~~~~~~~

Measures request execution duration using ``time.perf_counter()`` and appends the ``X-Process-Time`` diagnostic header to responses.

.. _logging-middleware:

7. LoggingMiddleware
~~~~~~~~~~~~~~~~~~~~

Outputs formatted single-line console request logs including timestamp, status code (with optional ANSI colors via ``LOGGING_COLORS``), HTTP method, path, execution latency in milliseconds, and client IP. When enabled alongside ``routly runserver``, duplicate ``wsgiref`` access logs are suppressed automatically.

.. _rate-limit-middleware:

8. RateLimitMiddleware & ``@rate_limit``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Enforces a thread-safe sliding-window rate limit globally or per endpoint (configured via ``RATE_LIMIT_REQUESTS``, ``RATE_LIMIT_WINDOW``, ``RATE_LIMIT_SCOPE``, and ``RATE_LIMIT_EXEMPT_PATHS``):

- Attaches ``X-RateLimit-Limit`` and ``X-RateLimit-Remaining`` headers to responses.
- Raises ``TooManyRequests`` (HTTP ``429``) with a ``Retry-After`` header when the threshold is exceeded.
- Set ``RATE_LIMIT_STORE = "routly.stores.RedisRateLimitStore"`` (with ``REDIS_URL``) to share sliding-window rate limits across multiple worker processes (e.g. ``gunicorn -w 4``).
- Use the ``@rate_limit(...)`` decorator for stricter limits or shared scopes on specific FBV endpoints:

.. code-block:: python

   from routly.decorators import rate_limit

   @app.post("/login")
   @rate_limit(requests=5, window=60, scope="auth")
   def login(request: Request) -> dict:
       return {"ok": True}

Writing Custom Middleware
-------------------------

Create custom middleware by subclassing ``BaseMiddleware``:

.. code-block:: python

   from typing import Optional
   from routly import Request, Response
   from routly.middleware.base import BaseMiddleware

   class CustomHeaderMiddleware(BaseMiddleware):
       def process_request(self, request: Request) -> Optional[Response]:
           # Return a Response to short-circuit the pipeline, or None to continue
           return None

       def process_response(self, request: Request, response: Response) -> Response:
           response.headers["X-Powered-By"] = "Routly"
           return response
