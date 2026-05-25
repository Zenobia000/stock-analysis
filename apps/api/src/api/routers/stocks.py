"""Stock search / metadata routes (placeholder for v2)."""
from __future__ import annotations

from fastapi import APIRouter

from api.core.config import DEFAULT_STOCK

router = APIRouter(prefix="/api/v2/stocks", tags=["stocks"])


@router.get("/default")
def get_default_stock() -> dict[str, str]:
    return {"stock_id": DEFAULT_STOCK}
