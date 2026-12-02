from typing import Any, Dict, List, Optional
from jinja2 import Environment, FileSystemLoader, select_autoescape
from routly.conf import settings
from routly.templating.helpers import DEFAULT_HELPERS


class TemplateEngine:
    """Jinja2 template rendering engine configured from application settings."""

    def __init__(self) -> None:
        """Initializes the Jinja2 environment from directories defined in settings.TEMPLATES."""
        self.templates_config: List[Dict[str, Any]] = settings.TEMPLATES

        template_dirs: List[Any] = []
        for config in self.templates_config:
            template_dirs.extend(config.get("DIRS", []))

        if template_dirs:
            self.env: Optional[Environment] = Environment(
                loader=FileSystemLoader(template_dirs),
                autoescape=select_autoescape(["html", "htm", "xml"]),
            )
            self.env.globals.update(DEFAULT_HELPERS)
        else:
            self.env = None

    def render(
        self, template_name: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Renders a Jinja2 template with the given context dictionary."""
        if self.env is None:
            raise RuntimeError(
                "Templates are not configured. Please specify 'DIRS' in settings.TEMPLATES"
            )

        if context is None:
            context = {}

        return self.env.get_template(template_name).render(**context)
