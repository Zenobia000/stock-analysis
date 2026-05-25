"""Pydantic v2 schemas for the v2 JSON API."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class TabSummary(BaseModel):
    """Tab metadata (no blocks) — listing endpoint."""
    index: int
    tab: str
    slug: str
    block_count: int


class BlockMeta(BaseModel):
    """Block metadata returned inside a tab detail."""
    index: int
    sort: int | None = None
    name: str
    model: str | None = None
    type: str | None = None
    width: int = 12  # 12-col grid
    options: str | None = None
    faq: str | None = None


class TabDetail(BaseModel):
    """Full tab structure: metadata + ordered block list."""
    index: int
    tab: str
    slug: str
    blocks: list[BlockMeta]


class BlockData(BaseModel):
    """Container for one block's resolved data.

    payload shape is type-specific; frontend dispatches by `type`.
    Errors are reported in `error`, not raised — keeps the dashboard partial-render safe.
    """
    type: str | None
    name: str
    model: str | None = None
    stock_id: str
    label_map: dict[str, str] = Field(default_factory=dict)
    payload: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    elapsed_ms: float = 0.0


Status = Literal["ok", "error"]
