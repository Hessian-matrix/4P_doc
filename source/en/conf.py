# Configuration file for the Sphinx documentation builder.

import os
from pathlib import Path

project = "4P_doc"
author = "4P_doc contributors"
copyright = "2026, 4P_doc contributors"
# Documentation revisions are independent of software versions; both languages use this repo's VERSION.
release = (Path(__file__).resolve().parents[2] / "VERSION").read_text(encoding="utf-8").strip()

# MyST is enabled so chapters can be authored directly in Markdown.
extensions = [
    "myst_parser",
]

# Both rst and md are kept: the index pages follow the Sphinx toctree style.
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]
language = "en"

html_theme = "sphinx_book_theme"
html_title = f"RoboBaton 4P Product Documentation V{release}"
html_show_sourcelink = False
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_js_files = ["language-switcher.js"]

# The Chinese and English projects share the same page paths; the switcher builds the matching
# cross-language link from the current page.
html_context = {
    "rtd_version": os.environ.get("READTHEDOCS_VERSION", "4pv2.main"),
    "docs_base_url_zh": "https://4p-docs.readthedocs.io",
    "docs_base_url_en": "https://4p-doc-en.readthedocs.io",
}

html_theme_options = {
    "repository_url": "",
    "use_repository_button": False,
    "use_issues_button": False,
    "use_edit_page_button": False,
    "home_page_in_toc": True,
    "show_navbar_depth": 2,
    "navbar_persistent": ["language-switcher", "search-button-field"],
}

# Generate stable anchors for Markdown headings so in-page and cross-page links stay valid.
myst_heading_anchors = 3

# Provider rejection and timeouts must remain explicit, not ignored or accepted as authorized.
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-the-linkcheck-builder
linkcheck_ignore = []
linkcheck_allow_unauthorized = False
linkcheck_timeout = 15
linkcheck_retries = 1
linkcheck_workers = 5
linkcheck_rate_limit_timeout = 15
