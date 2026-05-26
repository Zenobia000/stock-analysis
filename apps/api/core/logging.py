"""Structured rotating logger (from WBS 3.6.8)."""
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from api.core.config import LOG_DIR

_handler = RotatingFileHandler(
    LOG_DIR / "render.log", maxBytes=2_000_000, backupCount=3, encoding="utf-8",
)
_handler.setFormatter(logging.Formatter(
    "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
))

render_log = logging.getLogger("uanalyze.render")
render_log.setLevel(logging.INFO)
if not render_log.handlers:
    render_log.addHandler(_handler)
