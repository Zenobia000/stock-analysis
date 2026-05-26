"""Tab listing + detail routes."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from api.core.layout import get_tab_by_slug, load_tabs
from api.schemas.common import BlockMeta, TabDetail, TabSummary

router = APIRouter(prefix="/api/v2/tabs", tags=["tabs"])


@router.get("", response_model=list[TabSummary])
def list_tabs() -> list[TabSummary]:
    return [
        TabSummary(
            index=t.index, tab=t.tab, slug=t.slug,
            block_count=len(t.blocks),
        )
        for t in load_tabs()
    ]


@router.get("/{slug}", response_model=TabDetail)
def get_tab(slug: str) -> TabDetail:
    tab = get_tab_by_slug(slug)
    if tab is None:
        raise HTTPException(404, f"tab {slug} not found")
    blocks = [
        BlockMeta(
            index=i,
            sort=b.sort,
            name=b.name,
            model=b.model,
            type=b.type,
            width=b.width,
            options=b.options,
            faq=b.faq,
        )
        for i, b in enumerate(tab.sorted_blocks)
    ]
    return TabDetail(index=tab.index, tab=tab.tab, slug=tab.slug, blocks=blocks)
