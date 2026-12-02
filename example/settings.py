"""
Routly settings for the example application.

For more information on these settings, see the Routly documentation.
"""

from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent

# Quick-start development settings - unsuitable for production
# See: https://github.com/AlijonovUz/routly

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "routly-demo-secret-key-change-in-production"

# SECURITY WARNING: don't run with debug turned on in production!
# When DEBUG is True, detailed traceback screens are displayed on errors.
DEBUG = True

# Allowed host/domain names that this Routly site can serve.
# This is a security measure to prevent HTTP Host header attacks.
# Use '*' to allow all, or specify domains: ['example.com', '.subdomain.org']
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "*"]

# Middleware pipeline
# Middlewares process requests in order (top to bottom), and responses in
# reverse order (bottom to top), following the classic onion architecture.
MIDDLEWARE = [
    # Logs incoming HTTP requests with status code, duration, and client IP
    "routly.middleware.logging.LoggingMiddleware",
    # Measures and attaches the X-Process-Time execution header
    "routly.middleware.timing.ProcessTimeMiddleware",
    # Automatically compresses response bodies with GZip if supported
    "routly.middleware.gzip.GZipMiddleware",
    # Enforces ALLOWED_HOSTS and sets security headers (X-Frame-Options, etc.)
    "routly.middleware.security.SecurityMiddleware",
    # Handles Cross-Origin Resource Sharing (CORS) and preflight OPTIONS
    "routly.middleware.cors.CorsMiddleware",
    # Protects endpoints against abuse using a sliding-window IP rate limit
    "routly.middleware.ratelimit.RateLimitMiddleware",
    # Tamper-proof, cryptographically signed cookie session management
    "routly.middleware.session.SessionMiddleware",
    # Cross-Site Request Forgery (CSRF) protection for unsafe HTTP methods
    "routly.middleware.csrf.CsrfMiddleware",
]

# Template configuration
# DIRS specifies directories where Jinja2 searches for template files.
TEMPLATES = [
    {
        "DIRS": [BASE_DIR / "templates"],
    }
]

# Static files (CSS, JavaScript, Images)
# Native WhiteNoise delivery serves files from STATIC_ROOT at STATIC_URL.
# See: https://routly.readthedocs.io/en/latest/templates.html
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"

# Media files (User-uploaded avatars, documents, photos)
# Served dynamically from MEDIA_ROOT at MEDIA_URL via FileResponse.
# See: https://routly.readthedocs.io/en/latest/templates.html#media-uploads
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# API & Error formatting
# API_PREFIXES: URL prefixes that always return JSON error responses even without Accept headers.
# ERROR_FORMAT: 'auto' (header/prefix negotiation), 'json' (always JSON), or 'html' (always HTML/plain).
API_PREFIXES = ["/api/"]
ERROR_FORMAT = "auto"

# Cross-Origin Resource Sharing (CORS) settings
# CORS_ALLOWED_ORIGINS: List of origins permitted to make cross-origin requests.
# CORS_ALLOWED_CREDENTIALS: Set to True to allow cookies/auth headers with CORS.
CORS_ALLOWED_ORIGINS = ["*"]
CORS_ALLOWED_CREDENTIALS = True

# HTTP Security headers (SecurityMiddleware)
# SECURE_CONTENT_TYPE_NOSNIFF: Prevents browsers from MIME-type sniffing.
# SECURE_FRAME_OPTIONS: Protects against Clickjacking ('DENY' or 'SAMEORIGIN').
# SECURE_REFERRER_POLICY: Controls Referer header transmission to third parties.
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"

# Cookie Security (HTTPS in production)
# Set these to True in production so cookies are only transmitted over HTTPS.
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

# Response compression threshold (GZipMiddleware)
# Minimum response body size in bytes before GZip compression is triggered.
GZIP_MIN_LENGTH = 200

# Request logging (LoggingMiddleware)
# LOGGING_ENABLED: Enables formatted console logs for each HTTP request.
# LOGGING_COLORS: Adds ANSI color highlighting based on HTTP status codes.
LOGGING_ENABLED = True
LOGGING_COLORS = True

# Rate limiting (RateLimitMiddleware)
# Limits requests per client IP within a sliding time window in seconds.
# RATE_LIMIT_SCOPE: 'global' (per IP across all routes) or 'endpoint' (per IP and path).
# RATE_LIMIT_EXEMPT_PATHS: Exact paths or prefix wildcards (e.g. ['/webhooks/*']) excluded.
RATE_LIMIT_ENABLED = True
RATE_LIMIT_REQUESTS = 100
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_SCOPE = "global"
RATE_LIMIT_EXEMPT_PATHS = []
