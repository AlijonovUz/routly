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
    # Measures and attaches the X-Process-Time execution header
    "routly.middleware.timing.ProcessTimeMiddleware",
    # Automatically compresses response bodies with GZip if supported
    "routly.middleware.gzip.GZipMiddleware",
    # Enforces ALLOWED_HOSTS and sets security headers (X-Frame-Options, etc.)
    "routly.middleware.security.SecurityMiddleware",
    # Handles Cross-Origin Resource Sharing (CORS) and preflight OPTIONS
    "routly.middleware.cors.CorsMiddleware",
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
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"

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
