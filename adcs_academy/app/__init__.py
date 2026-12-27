"""ADCS Academy home screen: a page for the daily loop, served next to JupyterLab.

``adcs-academy app`` opens it. See ``adcs_academy.app.server`` for the routes and
``adcs_academy.app.api`` for the data it shows.
"""

from adcs_academy.app.server import (_jupyter_server_extension_points,  # noqa: F401
                               _load_jupyter_server_extension, launch)
