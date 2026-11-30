# Settings Reference

Routly automatically discovers settings from a `settings.py` file located in the application directory or from the module specified by the `ROUTLY_SETTINGS_MODULE` environment variable.

---

## Core Settings

| Setting | Default | Description |
|---|---|---|
| `DEBUG` | `False` | Enables detailed traceback debugger screens on errors. Never enable in production. |
| `SECRET_KEY` | `""` | Cryptographic secret key used for session signing and CSRF tokens. |
| `ALLOWED_HOSTS` | `[]` | List of allowed host/domain names to prevent HTTP Host header attacks (e.g. `['example.com', '.sub.org']`). |
| `MIDDLEWARE` | `[...]` | Ordered list of middleware dotted import paths. |
| `TEMPLATES` | `[]` | Template directory definitions for Jinja2. |
| `STATIC_URL` | `"/static/"` | URL prefix for serving static files. |
| `STATIC_ROOT` | `None` | Path to the directory containing static assets. |

---

## Security & Cookie Settings

| Setting | Default | Description |
|---|---|---|
| `SESSION_COOKIE_SECURE` | `False` | If `True`, session cookies are only transmitted over HTTPS connections. |
| `SESSION_COOKIE_HTTPONLY` | `True` | Prevents JavaScript access to the session cookie (XSS mitigation). |
| `SESSION_COOKIE_SAMESITE` | `"Lax"` | SameSite policy for session cookies (`"Lax"`, `"Strict"`, or `"None"`). |
| `CSRF_COOKIE_SECURE` | `False` | If `True`, CSRF cookies are only transmitted over HTTPS connections. |
| `CSRF_COOKIE_HTTPONLY` | `False` | Allows JavaScript to read the CSRF cookie for AJAX requests when `False`. |
| `CSRF_COOKIE_SAMESITE` | `"Lax"` | SameSite policy for CSRF cookies. |
| `SECURE_CONTENT_TYPE_NOSNIFF` | `True` | Sets `X-Content-Type-Options: nosniff`. |
| `SECURE_FRAME_OPTIONS` | `"DENY"` | Sets `X-Frame-Options` (`"DENY"` or `"SAMEORIGIN"`). |
| `SECURE_REFERRER_POLICY` | `"same-origin"` | Sets the `Referrer-Policy` header. |

---

## CORS & Compression Settings

| Setting | Default | Description |
|---|---|---|
| `CORS_ALLOWED_ORIGINS` | `[]` | Origins allowed to make cross-origin requests (`['*']` or specific domains). |
| `CORS_ALLOWED_CREDENTIALS` | `False` | Indicates whether cross-origin requests can include cookies or auth headers. |
| `GZIP_MIN_LENGTH` | `200` | Minimum response body length in bytes before GZip compression is triggered. |
