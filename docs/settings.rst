Settings Reference
==================

Routly automatically discovers settings from a ``settings.py`` module in your project or from the module specified by the ``ROUTLY_SETTINGS_MODULE`` environment variable.

Core Settings
-------------

.. list-table::
   :header-rows: 1
   :widths: 28 24 48

   * - Setting
     - Default
     - Description
   * - ``DEBUG``
     - ``True``
     - Enables detailed traceback debugger screens on errors. Always set to ``False`` in production.
   * - ``SECRET_KEY``
     - ``"routly-secret-key-default"``
     - Cryptographic secret key used for session signing. Replace with a strong random string in production.
   * - ``ALLOWED_HOSTS``
     - ``["*"]``
     - List of allowed host/domain names to prevent HTTP Host header attacks (e.g. ``["example.com", ".sub.org"]``).
   * - ``MIDDLEWARE``
     - ``[]``
     - Ordered list of middleware dotted import paths.
   * - ``TEMPLATES``
     - ``[]``
     - Template directory definitions for Jinja2 (e.g. ``[{"DIRS": [BASE_DIR / "templates"]}]``).
   * - ``STATIC_URL``
     - ``"/static/"``
     - URL prefix for serving static files.
   * - ``STATIC_ROOT``
     - ``None``
     - Filesystem path to the directory containing static assets.
   * - ``MEDIA_URL``
     - ``"/media/"``
     - URL prefix for serving dynamically uploaded user media files.
   * - ``MEDIA_ROOT``
     - ``None``
     - Filesystem path to the directory where uploaded media files are stored.
   * - ``API_PREFIXES``
     - ``["/api/"]``
     - URL path prefixes whose errors always serialize as JSON even without an ``Accept: application/json`` header.
   * - ``ERROR_FORMAT``
     - ``"auto"``
     - Error formatting mode: ``"auto"`` (header/prefix negotiation), ``"json"`` (always JSON), or ``"html"`` (never JSON). Raises ``ValueError`` on invalid values.

Security & Cookie Settings
--------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 18 52

   * - Setting
     - Default
     - Description
   * - ``SESSION_COOKIE_NAME``
     - ``"session"``
     - Name of the signed session cookie.
   * - ``SESSION_COOKIE_MAX_AGE``
     - ``1209600``
     - Session lifetime in seconds (defaults to 14 days).
   * - ``SESSION_COOKIE_PATH``
     - ``"/"``
     - Path attribute for the session cookie.
   * - ``SESSION_COOKIE_SECURE``
     - ``False``
     - If ``True``, session cookies are transmitted only over HTTPS.
   * - ``SESSION_COOKIE_HTTPONLY``
     - ``True``
     - Prevents JavaScript access to the session cookie (XSS mitigation).
   * - ``SESSION_COOKIE_SAMESITE``
     - ``"Lax"``
     - SameSite policy for session cookies (``"Lax"``, ``"Strict"``, or ``"None"``).
   * - ``CSRF_COOKIE_NAME``
     - ``"csrftoken"``
     - Name of the CSRF cookie.
   * - ``CSRF_COOKIE_PATH``
     - ``"/"``
     - Path attribute for the CSRF cookie.
   * - ``CSRF_COOKIE_SECURE``
     - ``False``
     - If ``True``, CSRF cookies are transmitted only over HTTPS.
   * - ``CSRF_COOKIE_HTTPONLY``
     - ``False``
     - Allows JavaScript to read the CSRF cookie for AJAX requests when ``False``.
   * - ``CSRF_COOKIE_SAMESITE``
     - ``"Lax"``
     - SameSite policy for CSRF cookies.
   * - ``CSRF_EXEMPT_PATHS``
     - ``[]``
     - Exact URL paths or wildcard prefixes (e.g. ``["/webhooks/*"]``) exempt from CSRF verification.
   * - ``SECURE_CONTENT_TYPE_NOSNIFF``
     - ``True``
     - Sets ``X-Content-Type-Options: nosniff``.
   * - ``SECURE_FRAME_OPTIONS``
     - ``"DENY"``
     - Sets ``X-Frame-Options`` (``"DENY"`` or ``"SAMEORIGIN"``).
   * - ``SECURE_REFERRER_POLICY``
     - ``"same-origin"``
     - Sets the ``Referrer-Policy`` header.
   * - ``SECURE_HSTS_SECONDS``
     - ``0``
     - ``Strict-Transport-Security`` max-age in seconds (disabled when ``0``).
   * - ``SECURE_HSTS_INCLUDE_SUBDOMAINS``
     - ``False``
     - Includes ``includeSubDomains`` in the HSTS header when ``True``.

CORS & Compression Settings
---------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 22 48

   * - Setting
     - Default
     - Description
   * - ``CORS_ALLOWED_ORIGINS``
     - ``["*"]``
     - Origins allowed to make cross-origin requests (``["*"]`` or explicit domains).
   * - ``CORS_ALLOWED_METHODS``
     - ``["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]``
     - HTTP methods permitted in CORS responses.
   * - ``CORS_ALLOWED_HEADERS``
     - ``["*"]``
     - Request headers allowed by CORS preflight checks.
   * - ``CORS_ALLOWED_CREDENTIALS``
     - ``False``
     - Indicates whether cross-origin requests may include cookies or credentials.
   * - ``CORS_MAX_AGE``
     - ``86400``
     - Duration in seconds that preflight responses can be cached.
   * - ``CORS_EXPOSE_HEADERS``
     - ``[]``
     - Response header names exposed to cross-origin browser JavaScript via ``Access-Control-Expose-Headers``.
   * - ``GZIP_MIN_LENGTH``
     - ``200``
     - Minimum response body length in bytes before GZip compression is triggered.
   * - ``GZIP_COMPRESS_LEVEL``
     - ``6``
     - GZip compression level (``1`` to ``9``).

Logging & Rate Limiting Settings
--------------------------------

.. list-table::
   :header-rows: 1
   :widths: 30 22 48

   * - Setting
     - Default
     - Description
   * - ``LOGGING_ENABLED``
     - ``True``
     - Enables console request logs in ``LoggingMiddleware``.
   * - ``LOGGING_COLORS``
     - ``True``
     - Enables ANSI color formatting based on HTTP status codes.
   * - ``RATE_LIMIT_ENABLED``
     - ``True``
     - Enables per-IP rate limiting in ``RateLimitMiddleware``.
   * - ``RATE_LIMIT_REQUESTS``
     - ``100``
     - Maximum requests allowed per client within ``RATE_LIMIT_WINDOW``.
   * - ``RATE_LIMIT_WINDOW``
     - ``60``
     - Sliding time window duration in seconds.
   * - ``RATE_LIMIT_SCOPE``
     - ``"global"``
     - Rate-limit key strategy (``"global"`` per IP or ``"endpoint"`` per IP and path).
   * - ``RATE_LIMIT_EXEMPT_PATHS``
     - ``[]``
     - Exact URL paths or wildcard prefixes (e.g. ``["/webhooks/*"]``) excluded from global limiting.
   * - ``RATE_LIMIT_STORE``
     - ``None``
     - Optional rate-limit store instance, class, or dotted import path (e.g. ``"routly.stores.RedisRateLimitStore"``).
   * - ``SESSION_STORE``
     - ``None``
     - Optional server-side session store (e.g. ``"routly.stores.RedisSessionStore"``); defaults to signed cookies.
   * - ``REDIS_URL``
     - ``"redis://localhost:6379/0"``
     - Default Redis connection URL used by Redis store backends when no explicit client is supplied.
   * - ``API_KEYS``
     - ``[]``
     - List of valid API keys verified by ``require_api_key()`` from ``routly.decorators``.
