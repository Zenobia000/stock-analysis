"""Block data routes — returns resolved (fetched+normalised) data for one block."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from api.clients.uanalyze import UanalyzeClient
from api.core.config import DEFAULT_STOCK
from api.core.layout import get_tab_by_index
from api.schemas.common import BlockData
from api.services.block_service import resolve_block

router = APIRouter(prefix="/api/v2/blocks", tags=["blocks"])

_client = UanalyzeClient()


@router.get("/{tab_index}/{block_idx}/data", response_model=BlockData)
def get_block_data(
    tab_index: int,
    block_idx: int,
    stock_id: str | None = None,
) -> BlockData:
    tab = get_tab_by_index(tab_index)
    if tab is None:
        raise HTTPException(404, f"tab {tab_index} not found")
    blocks = tab.sorted_blocks
    if not 0 <= block_idx < len(blocks):
        raise HTTPException(404, f"block index {block_idx} out of range")
    sid = stock_id or DEFAULT_STOCK
    return resolve_block(blocks[block_idx], sid, _client)
