"""Block data resolver — fetches and lightly normalises data for one block.

Strategy: keep the backend "thin" — fetch raw API payload, extract `label_map`,
attach metadata. The React frontend owns all visual layout (ECharts /
Lightweight Charts) so we don't need 16 type-specific renderers anymore.

Type-specific shaping (only where the raw payload is awkward) lives in
small helper functions below.
"""
from __future__ import annotations

import time
import traceback
from typing import Any

from api.clients.uanalyze import UanalyzeClient
from api.core.labels import extract_label_map
from api.core.layout import Block
from api.core.logging import render_log
from api.schemas.common import BlockData


def resolve_block(block: Block, stock_id: str, client: UanalyzeClient) -> BlockData:
    """Fetch + normalise one block. Always returns BlockData; never raises."""
    started = time.perf_counter()
    bd = BlockData(
        type=block.type,
        name=block.name,
        model=block.model,
        stock_id=stock_id,
    )
    try:
        bd.payload = _fetch_payload(block, stock_id, client)
        bd.label_map = extract_label_map(bd.payload.get("data") if isinstance(bd.payload, dict) else None)
        bd.elapsed_ms = (time.perf_counter() - started) * 1000
        render_log.info(
            "block_ok type=%s model=%s stock=%s elapsed_ms=%.1f",
            block.type, block.model, stock_id, bd.elapsed_ms,
        )
    except Exception as e:
        bd.error = f"{type(e).__name__}: {e}"
        bd.elapsed_ms = (time.perf_counter() - started) * 1000
        render_log.error(
            "block_err type=%s model=%s stock=%s err=%r\n%s",
            block.type, block.model, stock_id, e, traceback.format_exc(),
        )
    return bd


# ---------------------------------------------------------------------------
# payload fetchers
# ---------------------------------------------------------------------------

def _fetch_payload(block: Block, stock_id: str, client: UanalyzeClient) -> dict[str, Any]:
    t = block.type
    if t in {"content"}:
        return _fetch_content(block, stock_id, client)
    if t in {"companyInfo"}:
        return client.get_dataset("Company_Introduction", stock_id)
    if t in {"radarSelection"}:
        # OLD radar.py uses cronjob (get_dataset), NOT the radar_setting endpoint
        # (which requires user-scoped auth that may not be in the cookie jar).
        if block.model:
            return client.get_dataset(block.model, stock_id)
        return {}
    if t in {"stockNote"}:
        return client.get_stock_note()
    if t in {"calculator", "(empty)"}:
        return {}
    if t in {"stockComparison"}:
        return _fetch_stock_comparison(block, stock_id, client)
    # Default path: cronjob dataset by model + stock
    if block.model:
        return client.get_dataset(block.model, stock_id)
    return {}


def _fetch_content(block: Block, stock_id: str, client: UanalyzeClient) -> dict[str, Any]:
    """`content` blocks:
       - model `article/<id>` → article endpoint
       - else (e.g. Company_Introduction) → cronjob dataset
    """
    model = block.model or ""
    if not model:
        return {}
    if model.startswith("article/"):
        article_id = model.split("/", 1)[1]
        try:
            return client.get_article(article_id)
        except Exception:
            return {}
    try:
        return client.get_dataset(model, stock_id)
    except Exception:
        return {}


# stockComparison needs two API hops:
#   1. <pool_model>/<stock_id> → peer id list
#   2. StockComparison/<id>    → per-stock metrics (for target + each peer)
# Return shape preserves the original pool payload and adds a `compare` block
# with one column per stock id.
COMPARE_MODEL = "StockComparison"
MAX_PEERS = 6


def _fetch_stock_comparison(block: Block, stock_id: str, client: UanalyzeClient) -> dict[str, Any]:
    pool_model = block.model or "StockComparisonStockPool"
    pool_payload = client.get_dataset(pool_model, stock_id)
    pool_data = pool_payload.get("data") or {}
    peer_ids_raw = pool_data.get("data") or []
    if not isinstance(peer_ids_raw, list):
        peer_ids_raw = []
    peer_ids = [str(x) for x in peer_ids_raw[:MAX_PEERS]]

    columns: list[dict[str, Any]] = []
    for sid in [stock_id, *peer_ids]:
        try:
            payload = client.get_dataset(COMPARE_MODEL, sid)
            d = payload.get("data") or {}
            columns.append({
                "stock_id": sid,
                "name": d.get("stock_name") or sid,
                "metrics": d.get("data") or {},
                "error": None,
            })
        except Exception as e:
            columns.append({
                "stock_id": sid,
                "name": sid,
                "metrics": {},
                "error": str(e),
            })

    # Attach onto the pool payload so frontend has both pool + compare data
    pool_payload["compare"] = {
        "columns": columns,
        "target_stock_id": stock_id,
        "peer_count": len(peer_ids),
    }
    return pool_payload
