"""FastAPI app — layout-driven dashboard.

Routes:
  GET  /                          → redirect to default tab
  GET  /tab/{slug}                → render dashboard shell for a tab
  GET  /api/block/{tab_index}/{block_idx}?stock_id=...  → render single block (htmx loaded)
  GET  /api/tab/{tab_index}/blocks?stock_id=...         → render all blocks for a tab
"""
from __future__ import annotations

import logging
import os
import time
import traceback
from logging.handlers import RotatingFileHandler
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.client import UanalyzeClient
from app.components import get_renderer, known_types
from app.layout import get_tab_by_index, get_tab_by_slug, load_tabs

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = Jinja2Templates(directory=str(ROOT / "app" / "templates"))
STATIC = ROOT / "app" / "static"
STATIC.mkdir(parents=True, exist_ok=True)

load_dotenv(ROOT / ".env")
DEFAULT_STOCK = os.environ.get("DEFAULT_STOCK_ID", "1101")

# 3.6.8 structured logging: render failures land here instead of being swallowed.
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
_handler = RotatingFileHandler(
    LOG_DIR / "render.log", maxBytes=2_000_000, backupCount=3, encoding="utf-8",
)
_handler.setFormatter(logging.Formatter(
    "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
))
_render_log = logging.getLogger("uanalyze.render")
_render_log.setLevel(logging.INFO)
_render_log.addHandler(_handler)

app = FastAPI(title="uanalyze 股泰驛站 rebuild")
app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")

# Single shared client (cookies are session-stable)
_client = UanalyzeClient()


def get_stock_id(request: Request) -> str:
    return (
        request.query_params.get("stock_id")
        or request.cookies.get("stock_id")
        or DEFAULT_STOCK
    )


@app.get("/", response_class=HTMLResponse)
def index() -> Response:
    tabs = load_tabs()
    if not tabs:
        return HTMLResponse("<h1>No tabs configured</h1>", status_code=500)
    return RedirectResponse(url=f"/tab/{tabs[0].slug}")


@app.get("/tab/{slug}", response_class=HTMLResponse)
def tab_page(slug: str, request: Request, stock_id: str | None = None) -> Response:
    tab = get_tab_by_slug(slug)
    if tab is None:
        raise HTTPException(404, f"tab {slug} not found")
    sid = stock_id or get_stock_id(request)
    context = {
        "request": request,
        "tabs": load_tabs(),
        "current_tab": tab,
        "stock_id": sid,
        "known_types": known_types(),
    }
    resp = TEMPLATES.TemplateResponse(
        request,
        "dashboard.html",
        context,
    )
    resp.set_cookie("stock_id", sid, max_age=3600 * 24 * 30, samesite="lax")
    return resp


@app.get("/api/tab/{tab_index}/blocks", response_class=HTMLResponse)
def tab_blocks(tab_index: int, request: Request, stock_id: str | None = None) -> HTMLResponse:
    """Return grid of placeholder cards. Each card lazy-loads its content when
    scrolled into view (htmx hx-trigger='intersect once')."""
    tab = get_tab_by_index(tab_index)
    if tab is None:
        raise HTTPException(404)
    sid = stock_id or get_stock_id(request)
    parts: list[str] = []
    for idx, b in enumerate(tab.sorted_blocks):
        type_badge = (b.type or "unknown")
        parts.append(
            f"<div class='{b.col_class} block-wrap'>"
            f"  <div class='card block-card block-placeholder'"
            f"       hx-get='/api/block/{tab.index}/{idx}?stock_id={sid}'"
            f"       hx-trigger='intersect once'"
            f"       hx-swap='outerHTML'"
            f"       style='min-height:180px;'>"
            f"    <div class='card-header'><strong>{_e(b.name)}</strong>"
            f"      <span class='badge bg-light text-dark ms-2'>{_e(type_badge)}</span></div>"
            f"    <div class='card-body p-2'>"
            f"      <div class='skeleton-bar' style='width:90%;'></div>"
            f"      <div class='skeleton-bar' style='width:70%;'></div>"
            f"      <div class='skeleton-bar' style='width:80%;'></div>"
            f"    </div>"
            f"  </div>"
            f"</div>"
        )
    return HTMLResponse("".join(parts))


def _e(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
              .replace('"', "&quot;"))


@app.get("/api/block/{tab_index}/{block_idx}", response_class=HTMLResponse)
def single_block(
    tab_index: int, block_idx: int, request: Request, stock_id: str | None = None
) -> HTMLResponse:
    tab = get_tab_by_index(tab_index)
    if tab is None:
        raise HTTPException(404)
    blocks = tab.sorted_blocks
    if not 0 <= block_idx < len(blocks):
        raise HTTPException(404)
    sid = stock_id or get_stock_id(request)
    return HTMLResponse(_render_block_safe(blocks[block_idx], sid))


def _render_block_safe(block, stock_id: str) -> str:
    renderer = get_renderer(block.type)
    started = time.perf_counter()
    try:
        html = renderer(block, stock_id, _client)
        elapsed_ms = (time.perf_counter() - started) * 1000
        _render_log.info(
            "block_ok type=%s model=%s stock=%s elapsed_ms=%.1f",
            block.type, block.model, stock_id, elapsed_ms,
        )
        return html
    except Exception as e:
        _render_log.error(
            "block_err type=%s model=%s stock=%s err=%r\n%s",
            block.type, block.model, stock_id, e, traceback.format_exc(),
        )
        return (
            f"<div class='card border-danger'><div class='card-body'>"
            f"<strong>{block.name}</strong>"
            f"<p class='text-danger small mb-0'>render error: {e}</p></div></div>"
        )
