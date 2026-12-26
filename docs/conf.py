# -*- coding: utf-8 -*-
"""Sphinx configuration."""

from importlib import metadata

# Project name for page title
project = "Pyckles"
author = "A* Vienna software team"
copyright = "2019-%Y, A* Vienna software team"  # %Y -> current year
release = version = metadata.version("pyckles")

extensions = [
    "sphinx.ext.todo",  # Allows ".. todo::" in docstrings
    "sphinx.ext.autodoc",  # For API documentation from docstrings
    "sphinx.ext.autosummary",  # For API documentation from docstrings
    "sphinx.ext.intersphinx",  # For cross-linking API docs
    "sphinx.ext.napoleon",  # For Numpy-style docstrings (better than numpydoc)
    "sphinx_copybutton",  # Adds "copy" buttons (duh) to code cells
    "myst_nb",  # For markdown parsing and MyST Notebooks
    "sphinx_issues",  # For linking GitHub issues in RTD
]

# Link to templates for API documentation of modules, classes etc.
templates_path = ["_templates"]

# The JOSS paper is not part of the documentation
exclude_patterns = ["_build", "joss_paper"]

autosummary_generate = True  # Run autosummary generation
napoleon_numpy_docstring = True  # Allow Numpy-style docstrings
napoleon_use_admonition_for_references = True
todo_include_todos = True  # Actually process ".. todo::" thingies

# Link to repo for "sphinx_issues" extension
issues_github_path = "AstarVienna/Pyckles"

# Enables cross-linking API docs via e.g. {class}`~astropy.table.Table`
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable/", None),
    "astropy": ("https://docs.astropy.org/en/stable/", None),
    "synphot": ("https://synphot.readthedocs.io/en/latest/", None),
}

source_encoding = "utf-8"
# Link file types to parsers
source_suffix = {
    ".rst": "restructuredtext",  # default
    ".myst": "myst-nb",
    ".md": "myst-nb",
}

myst_enable_extensions = [
    "colon_fence",  # Allows ":::{note}" for text, renders better on GitHub
    "deflist",  # Allows definition lists
]
# Allow linking to headings, e.g. [](index.md#installation)
myst_heading_anchors = 3

nb_execution_timeout = 600  # [s]
nb_execution_mode = "auto"  # Run those without output
# Fail the build if an example is broken, instead of publishing the traceback
nb_execution_raise_on_error = True

# Design theme and config options for overall page
html_theme = "sphinx_book_theme"
html_title = "Pyckles"
html_theme_options = {
    "repository_url": "https://github.com/AstarVienna/Pyckles",
    "use_repository_button": True,
    "use_download_button": True,  # allow download of individual pages
    "home_page_in_toc": True,
    "show_toc_level": 2,  # page-level TOC on the right sidebar, 3 -> up to ##
}

# see https://sphinx-book-theme.readthedocs.io/en/stable/sections/sidebar-primary.html
html_sidebars = {
    "**": [
        "navbar-logo.html",
        "search-field.html",
        "sbt-sidebar-nav.html",
    ]
}
