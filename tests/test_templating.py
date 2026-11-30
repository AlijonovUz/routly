import pytest
from routly.templating import TemplateEngine
from routly.templating.helpers import static


def test_static_helper_function():
    from routly.conf import settings

    settings.STATIC_URL = "/static/"
    assert static("css/style.css") == "/static/css/style.css"
    assert static("/css/style.css") == "/static/css/style.css"

    settings.STATIC_URL = "/assets"
    assert static("logo.png") == "/assets/logo.png"


def test_template_engine_renders_correctly(tmp_path):
    from routly.conf import settings

    orig_templates = settings.TEMPLATES
    try:
        settings.TEMPLATES = [{"DIRS": [tmp_path]}]
        template_file = tmp_path / "greeting.html"
        template_file.write_text("<h1>Salom, {{ name }}!</h1>", encoding="utf-8")

        engine = TemplateEngine()
        html = engine.render("greeting.html", context={"name": "Ali"})

        assert html == "<h1>Salom, Ali!</h1>"
    finally:
        settings.TEMPLATES = orig_templates


def test_template_engine_static_helper_in_template(tmp_path):
    from routly.conf import settings

    orig_templates = settings.TEMPLATES
    orig_url = settings.STATIC_URL
    try:
        settings.TEMPLATES = [{"DIRS": [tmp_path]}]
        settings.STATIC_URL = "/static/"

        template_file = tmp_path / "asset.html"
        template_file.write_text(
            "<link href=\"{{ static('main.css') }}\">", encoding="utf-8"
        )

        engine = TemplateEngine()
        html = engine.render("asset.html")

        assert html == '<link href="/static/main.css">'
    finally:
        settings.TEMPLATES = orig_templates
        settings.STATIC_URL = orig_url


def test_template_engine_unconfigured_raises_error():
    from routly.conf import settings

    orig_templates = settings.TEMPLATES
    try:
        settings.TEMPLATES = []
        engine = TemplateEngine()

        with pytest.raises(RuntimeError, match="Templates are not configured"):
            engine.render("index.html")
    finally:
        settings.TEMPLATES = orig_templates
