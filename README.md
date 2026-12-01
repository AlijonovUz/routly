# Routly

<p align="center">
  <img src="https://raw.githubusercontent.com/AlijonovUz/routly/main/example/static/images/logo.png" alt="Routly Logo" width="140" />
</p>

<p align="center">
  <strong>A lightweight, modular, modern Python microframework for Web & REST APIs.</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/routly/"><img src="https://img.shields.io/pypi/v/routly.svg?color=blue&logo=pypi&logoColor=white" alt="PyPI version"></a>
  <a href="https://routly.readthedocs.io/"><img src="https://readthedocs.org/projects/routly/badge/?version=latest" alt="Documentation Status"></a>
  <a href="https://pypi.org/project/routly/"><img src="https://img.shields.io/pypi/pyversions/routly.svg?logo=python&logoColor=white" alt="Python Versions"></a>
  <a href="https://github.com/AlijonovUz/routly/actions"><img src="https://img.shields.io/github/actions/workflow/status/AlijonovUz/routly/pypi-push.yml?branch=production&label=tests" alt="Build Status"></a>
  <a href="https://github.com/AlijonovUz/routly/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License"></a>
  <a href="https://github.com/AlijonovUz/routly"><img src="https://img.shields.io/github/stars/AlijonovUz/routly?style=flat&logo=github" alt="GitHub Stars"></a>
</p>

---

## Overview

**Routly** is crafted for developers who desire the simplicity and elegance of modern microframeworks combined with enterprise-grade security and production WSGI reliability. It provides first-class REST API primitives, automatic content negotiation, double-submit CSRF defense, signed cookie sessions, and an interactive Tailwind CSS dark-mode debugger.

---

## Key Features

- **Expressive & Typed Routing:** Compiled regex path matching with typed converters (`/users/{id:int}`, `float`, `slug`, `uuid`, `path`), multi-method routes, and modular `Router(prefix=...)` mounting via `include_router`.
- **Built-In CLI (`routly`):** Scaffold projects (`routly create`), run an auto-reloading dev server (`routly runserver --reload`), inspect routes (`routly routes`), and generate secret keys (`routly secretkey`).
- **First-Class REST APIs:** Native serialization for Python dictionaries and lists to `application/json`, plus HTTP status tuples (`{"ok": True}, 201`).
- **Standard HTTP Verbs:** Intuitive decorators (`@app.get`, `@app.post`, `@app.put`, `@app.patch`, `@app.delete`, `@app.route`).
- **Lifecycle & Custom Error Handling:** Thread-safe `@app.on_startup` / `@app.on_shutdown` hooks and `@app.error_handler(...)` for status codes or exception classes.
- **Modular Middleware Onion:**
  - `SecurityMiddleware`: Domain whitelisting (`ALLOWED_HOSTS`), clickjacking defense (`X-Frame-Options`), MIME-sniffing prevention, and HSTS.
  - `CsrfMiddleware`: Double-submit cookie defense for state-changing HTTP methods.
  - `SessionMiddleware`: Tamper-proof, HMAC-SHA256 cryptographically signed cookies.
  - `CorsMiddleware`: Cross-Origin Resource Sharing with customizable origins and preflight handling.
  - `GZipMiddleware`: On-the-fly response payload compression.
  - `ProcessTimeMiddleware`: High-precision latency diagnostics in `X-Process-Time`.
- **Intelligent Content Negotiation:** API endpoints receive clean JSON errors, while browser clients get an interactive developer error screen.
- **Tailwind Dark-Mode Debugger:** Visual traceback inspection with one-click clipboard copying and client headers display.
- **Integrated Templating:** Jinja2 rendering equipped with `{{ static(...) }}` and `{{ csrf_input() }}` helpers.
- **Built-in Static Delivery:** Seamless asset serving powered by WhiteNoise.
- **WSGI Standard:** Deploy directly on Gunicorn, uWSGI, Granian, or Waitress.

---

## Installation

```bash
pip install routly
```

Or install with development dependencies:

```bash
pip install "routly[dev]"
```

---

## Example Project

A complete, production-grade example application featuring authentication, session management, CSRF protection, and REST API CRUD is available in the [`example/`](https://github.com/AlijonovUz/routly/tree/main/example) directory.

To run the showcase application locally:

```bash
python example/main.py
```

---

## Testing

Run the comprehensive unit test suite with pytest:

```bash
pytest tests/
```

---

## License

Created by **Abdulbosit Alijonov**.  
Distributed under the MIT License.
