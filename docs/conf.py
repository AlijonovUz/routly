import os
import sys

sys.path.insert(0, os.path.abspath(".."))

import routly

project = "Routly"
copyright = "2026, Abdulbosit Alijonov"
author = "Abdulbosit Alijonov"
release = getattr(routly, "__version__", "0.1.2")
version = ".".join(release.split(".")[:2])

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx_copybutton",
]

exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

language = "en"

html_theme = "furo"
html_title = f"Routly {release}"
html_static_path = ["_static"]
html_logo = "_static/logo.png"
html_favicon = "_static/favicon.svg"

html_theme_options = {
    "sidebar_hide_name": False,
    "navigation_with_keys": True,
    "source_repository": "https://github.com/AlijonovUz/routly/",
    "source_branch": "main",
    "source_directory": "docs/",
}

autodoc_member_order = "bysource"
autodoc_typehints = "description"
napoleon_google_docstring = True
napoleon_numpy_docstring = False

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}
