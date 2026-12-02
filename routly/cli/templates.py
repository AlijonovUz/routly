"""Project scaffolding templates used by the Routly CLI."""

STYLES_CSS_TEMPLATE: str = """
:root {
  --bg-color: #080c14;
  --card-bg: rgba(15, 23, 42, 0.65);
  --card-border: rgba(255, 255, 255, 0.08);
  --card-border-hover: rgba(99, 102, 241, 0.35);
  --text-main: #f8fafc;
  --text-muted: #94a3b8;
  --text-dim: #64748b;
  --accent-cyan: #38bdf8;
  --accent-indigo: #6366f1;
  --accent-purple: #a855f7;
  --accent-emerald: #10b981;
  --font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-family);
  background-color: var(--bg-color);
  color: var(--text-main);
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  padding: 60px 20px 40px;
  background-image:
    radial-gradient(circle at 50% 0%, rgba(99, 102, 241, 0.14), transparent 50%),
    radial-gradient(circle at 85% 60%, rgba(56, 189, 248, 0.08), transparent 45%);
  background-attachment: fixed;
}

.welcome-container {
  width: 100%;
  max-width: 820px;
  text-align: center;
}

.logo-wrapper {
  margin-bottom: 22px;
  display: inline-block;
  animation: float 4s ease-in-out infinite;
}

.logo-img {
  width: 78px;
  height: 78px;
  border-radius: 20px;
  box-shadow: 0 12px 30px -5px rgba(99, 102, 241, 0.45);
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-6px); }
}

.title {
  font-size: 2.3rem;
  font-weight: 800;
  letter-spacing: -0.025em;
  margin-bottom: 12px;
  background: linear-gradient(135deg, #ffffff 0%, #cbd5e1 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.subtitle {
  color: var(--text-muted);
  font-size: 1.05rem;
  line-height: 1.6;
  max-width: 620px;
  margin: 0 auto 28px;
}

code {
  font-family: var(--font-mono);
  background: rgba(255, 255, 255, 0.08);
  padding: 2px 7px;
  border-radius: 5px;
  font-size: 0.88em;
  color: var(--accent-cyan);
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.status-bar {
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 36px;
}

.status-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: var(--font-mono);
  font-size: 0.8rem;
  font-weight: 600;
  padding: 6px 14px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--card-border);
  border-radius: 9999px;
  color: var(--text-main);
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent-emerald);
  box-shadow: 0 0 8px var(--accent-emerald);
}

.card {
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: 16px;
  padding: 24px;
  text-align: left;
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  margin-bottom: 24px;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
}

.card-title {
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--accent-cyan);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-bottom: 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-subtitle {
  font-size: 0.72rem;
  color: var(--text-dim);
  text-transform: none;
  letter-spacing: normal;
  font-weight: 500;
}

.code-window {
  background: #060910;
  border: 1px solid var(--card-border);
  border-radius: 12px;
  overflow: hidden;
}

.code-header {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  background: rgba(255, 255, 255, 0.03);
  border-bottom: 1px solid var(--card-border);
}

.window-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
}

.dot-close { background: #ef4444; }
.dot-min { background: #eab308; }
.dot-max { background: #22c55e; }

.window-title {
  margin-left: 8px;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  color: var(--text-dim);
}

.code-block {
  padding: 16px 20px;
  font-family: var(--font-mono);
  font-size: 0.88rem;
  color: #e2e8f0;
  line-height: 1.7;
  overflow-x: auto;
  white-space: pre;
}

.code-block code {
  background: transparent;
  padding: 0;
  border: none;
  font-size: inherit;
  color: inherit;
}

.keyword { color: #c084fc; font-weight: 600; }
.func { color: #38bdf8; }
.string { color: #a5f3fc; }

.grid-2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.panel {
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid var(--card-border);
  border-radius: 12px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 14px;
}

.panel-header {
  font-size: 0.82rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.panel-desc {
  font-size: 0.88rem;
  color: var(--text-muted);
  line-height: 1.5;
}

.btn-rest {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  padding: 10px 14px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--card-border);
  border-radius: 8px;
  text-decoration: none;
  color: var(--text-main);
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: inherit;
}

.btn-rest:hover {
  background: rgba(255, 255, 255, 0.07);
  border-color: var(--card-border-hover);
  transform: translateY(-1px);
}

.method-tag {
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 6px;
  color: var(--accent-emerald);
  background: rgba(16, 185, 129, 0.12);
}

.method-docs {
  color: var(--accent-cyan);
  background: rgba(56, 189, 248, 0.12);
}

.path-tag {
  font-family: var(--font-mono);
  font-size: 0.82rem;
  color: var(--text-muted);
}

.response-box {
  background: #060910;
  border: 1px solid var(--card-border);
  border-radius: 8px;
  padding: 10px 14px;
  font-family: var(--font-mono);
  font-size: 0.8rem;
  color: var(--accent-emerald);
  display: none;
  white-space: pre-wrap;
}

.footer {
  margin-top: 20px;
  font-size: 0.82rem;
  color: var(--text-dim);
  text-align: center;
}

@media (max-width: 720px) {
  .grid-2 { grid-template-columns: 1fr; }
  .title { font-size: 1.85rem; }
}
"""

INDEX_HTML_TEMPLATE: str = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ title }} • Routly</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32' width='32' height='32' fill='none'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0%25' y1='0%25' x2='100%25' y2='100%25'%3E%3Cstop offset='0%25' stop-color='%2338bdf8'/%3E%3Cstop offset='100%25' stop-color='%23a855f7'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='32' height='32' rx='8' fill='%23090d16'/%3E%3Cline x1='9' y1='7' x2='9' y2='25' stroke='url(%23g)' stroke-width='3.5' stroke-linecap='round'/%3E%3Cpath d='M 9 8.5 C 20 8.5 24 11 24 15 C 24 19 19 20.5 12 20.5' stroke='url(%23g)' stroke-width='3.5' stroke-linecap='round' fill='none'/%3E%3Cpath d='M 15 19 L 24 26' stroke='url(%23g)' stroke-width='3.5' stroke-linecap='round'/%3E%3C/svg%3E">
  <link rel="stylesheet" href="{{ static('css/styles.css') }}">
</head>
<body>
  <main class="welcome-container">
    <div class="logo-wrapper">
      <svg class="logo-img" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="none">
        <defs>
          <linearGradient id="routly-brand" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#38bdf8"/>
            <stop offset="50%" stop-color="#6366f1"/>
            <stop offset="100%" stop-color="#a855f7"/>
          </linearGradient>
          <filter id="soft-glow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="3" result="blur"/>
            <feComposite in="SourceGraphic" in2="blur" operator="over"/>
          </filter>
        </defs>
        <rect width="100" height="100" rx="24" fill="#090d16"/>
        <rect x="1.5" y="1.5" width="97" height="97" rx="22.5" stroke="url(#routly-brand)" stroke-width="1.5" stroke-opacity="0.3" fill="none"/>
        <line x1="28" y1="22" x2="28" y2="78" stroke="url(#routly-brand)" stroke-width="10" stroke-linecap="round"/>
        <path d="M 28 26 C 64 26 76 34 76 46 C 76 58 62 62 38 62" stroke="url(#routly-brand)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        <path d="M 48 58 L 72 79" stroke="url(#routly-brand)" stroke-width="10" stroke-linecap="round"/>
        <polygon points="76,67 83,81 68,82" fill="#a855f7" filter="url(#soft-glow)"/>
        <circle cx="46" cy="44" r="4.5" fill="#38bdf8" filter="url(#soft-glow)"/>
      </svg>
    </div>

    <h1 class="title">Welcome to {{ title }}!</h1>
    <p class="subtitle">
      The install worked successfully! You are seeing this page because <code>DEBUG = True</code>
      is enabled in <code>settings.py</code> and your Routly server is running smoothly.
    </p>

    <div class="status-bar">
      <div class="status-tag">
        <span class="dot"></span>
        <span>Routly v{{ version }}</span>
      </div>
      <div class="status-tag"><span>CSRF Protected</span></div>
      <div class="status-tag"><span>CORS Active</span></div>
      <div class="status-tag"><span>GZip Compression</span></div>
      <div class="status-tag"><span>Signed Sessions</span></div>
      <div class="status-tag"><span>Security Headers</span></div>
    </div>

    <div class="card">
      <div class="card-title">
        <span>Quickstart</span>
        <span class="card-subtitle">Entry point • main.py</span>
      </div>
      <div class="code-window">
        <div class="code-header">
          <span class="window-dot dot-close"></span>
          <span class="window-dot dot-min"></span>
          <span class="window-dot dot-max"></span>
          <span class="window-title">main.py</span>
        </div>
        <pre class="code-block"><code><span class="keyword">from</span> routly <span class="keyword">import</span> Request, RoutlyApp, __version__

app = RoutlyApp()


<span class="keyword">@app.get</span>(<span class="string">"/"</span>)
<span class="keyword">def</span> <span class="func">index</span>(request: Request) -> str:
    <span class="keyword">return</span> app.template(<span class="string">"index.html"</span>, {<span class="string">"title"</span>: <span class="string">"{{ title }}"</span>, <span class="string">"version"</span>: __version__})


<span class="keyword">@app.get</span>(<span class="string">"/api/health"</span>)
<span class="keyword">def</span> <span class="func">health</span>(request: Request) -> dict:
    <span class="keyword">return</span> {<span class="string">"status"</span>: <span class="string">"ok"</span>}</code></pre>
      </div>
    </div>

    <div class="card">
      <div class="card-title">
        <span>Next Steps</span>
        <span class="card-subtitle">API &amp; Documentation</span>
      </div>
      <div class="grid-2">
        <div class="panel">
          <div>
            <div class="panel-header" style="color: var(--accent-cyan);">
              <span>REST API Endpoint</span>
              <span class="card-subtitle">JSON</span>
            </div>
            <p class="panel-desc" style="margin-top: 8px;">
              Test your built-in JSON health endpoint directly from the browser.
            </p>
          </div>
          <button onclick="checkHealth()" class="btn-rest">
            <span class="method-tag">GET</span>
            <span class="path-tag">/api/health</span>
          </button>
          <pre id="health-result" class="response-box"></pre>
        </div>

        <div class="panel">
          <div>
            <div class="panel-header" style="color: var(--accent-purple);">
              <span>Learn Routly</span>
              <span class="card-subtitle">Docs</span>
            </div>
            <p class="panel-desc" style="margin-top: 8px;">
              Explore routing, middleware, Jinja2 helpers, and production deployment guides.
            </p>
          </div>
          <div style="display: flex; flex-direction: column; gap: 8px;">
            <a href="https://routly.readthedocs.io/" target="_blank" rel="noopener" class="btn-rest">
              <span class="method-tag method-docs">DOCS</span>
              <span class="path-tag">routly.readthedocs.io</span>
            </a>
            <a href="https://github.com/AlijonovUz/routly" target="_blank" rel="noopener" class="btn-rest">
              <span class="method-tag method-docs">REPO</span>
              <span class="path-tag">github.com/AlijonovUz/routly</span>
            </a>
          </div>
        </div>
      </div>
    </div>
  </main>

  <footer class="footer">
    <p>Routly • Modern Python Microframework for Web &amp; REST APIs</p>
  </footer>

  <script>
    async function checkHealth() {
      const box = document.getElementById("health-result");
      box.style.display = "block";
      box.textContent = "Loading...";
      try {
        const res = await fetch("/api/health", {
          headers: { "Accept": "application/json" }
        });
        const text = await res.text();
        try {
          const data = JSON.parse(text);
          box.textContent = `HTTP ${res.status} — ` + JSON.stringify(data);
        } catch {
          box.textContent = `HTTP ${res.status} — Routly server is not serving /api/health here.`;
        }
      } catch (err) {
        box.textContent = "Error: " + err.message;
      }
    }
  </script>
</body>
</html>
"""

MAIN_TEMPLATE: str = '''"""Application entry point."""

from routly import Request, RoutlyApp, __version__

app = RoutlyApp()


@app.get("/")
def index(request: Request) -> str:
    """Renders the home page."""
    return app.template("index.html", {{"title": "{project_name}", "version": __version__}})


@app.get("/api/health")
def health(request: Request) -> dict[str, str]:
    """Returns service health status."""
    return {{"status": "ok"}}


if __name__ == "__main__":
    from wsgiref.simple_server import make_server

    print("Server running at http://127.0.0.1:8000")
    with make_server("127.0.0.1", 8000, app) as server:
        server.serve_forever()
'''

SETTINGS_TEMPLATE: str = '''"""
Routly settings for {project_name}.

Generated by 'routly create'.

For the full list of settings and their values, see:
https://routly.readthedocs.io/en/latest/settings.html
"""

from pathlib import Path

# Build paths inside the project like this: BASE_DIR / "subdir".
BASE_DIR = Path(__file__).resolve().parent

# Quick-start development settings - unsuitable for production!
# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "{secret_key}"

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# Host/domain names that this Routly site can serve.
# See https://routly.readthedocs.io/en/latest/settings.html#core-settings
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

# Middleware pipeline (requests run top-to-bottom, responses bottom-to-top).
# See https://routly.readthedocs.io/en/latest/middleware.html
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

# Jinja2 template directories.
# See https://routly.readthedocs.io/en/latest/templates.html
TEMPLATES = [
    {{
        "DIRS": [BASE_DIR / "templates"],
    }}
]

# Static files (CSS, JavaScript, site assets) served via WhiteNoise.
# See https://routly.readthedocs.io/en/latest/templates.html
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"

# User-uploaded media files (avatars, documents) served dynamically via FileResponse.
# See https://routly.readthedocs.io/en/latest/templates.html#media-uploads
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Error response formatting ('auto' uses Accept/API_PREFIXES; 'json' forces JSON everywhere).
# See https://routly.readthedocs.io/en/latest/settings.html#core-settings
API_PREFIXES = ["/api/"]
ERROR_FORMAT = "auto"

# Structured console request logging (LoggingMiddleware).
# See https://routly.readthedocs.io/en/latest/middleware.html#logging-middleware
LOGGING_ENABLED = True
LOGGING_COLORS = True

# Sliding-window request throttling (RateLimitMiddleware).
# See https://routly.readthedocs.io/en/latest/middleware.html#rate-limit-middleware
RATE_LIMIT_ENABLED = True
RATE_LIMIT_REQUESTS = 100
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_SCOPE = "global"
RATE_LIMIT_EXEMPT_PATHS = []
'''

GITIGNORE_TEMPLATE: str = """__pycache__/
*.py[cod]
.venv/
venv/
.env
.pytest_cache/
"""
