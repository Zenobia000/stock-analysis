"""Tab + block layout loader (from output/analysis/blocks_per_tab.json)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from api.core.config import BLOCKS_FILE


@dataclass
class Block:
    sort: int | None
    name: str
    model: str | None
    type: str | None
    column: str | None
    options: str | None
    faq: str | None

    @property
    def width(self) -> int:
        """Block width on a 12-col grid (used by frontend layout)."""
        if not self.column:
            return 12
        m = self.column
        if "md-12" in m or "col-12" in m:
            return 12
        if "md-8" in m:
            return 8
        if "md-6" in m or "col-sm-6" in m:
            return 6
        if "md-4" in m:
            return 4
        return 12


@dataclass
class Tab:
    index: int
    tab: str
    tab_id: str | int | None
    pathname: str | None
    blocks: list[Block] = field(default_factory=list)

    @property
    def slug(self) -> str:
        if self.pathname:
            return self.pathname
        return str(self.tab_id) if self.tab_id else f"tab-{self.index}"

    @property
    def sorted_blocks(self) -> list[Block]:
        return sorted(self.blocks, key=lambda b: int(b.sort or 0))


_TABS_CACHE: list[Tab] | None = None


def load_tabs() -> list[Tab]:
    global _TABS_CACHE
    if _TABS_CACHE is not None:
        return _TABS_CACHE
    if not BLOCKS_FILE.exists():
        raise FileNotFoundError(
            f"{BLOCKS_FILE} not found — run `uv run python scripts/extract_blocks.py`"
        )
    raw = json.loads(BLOCKS_FILE.read_text(encoding="utf-8"))
    tabs: list[Tab] = []
    for t in raw:
        blocks = [
            Block(
                sort=b.get("sort"),
                name=b.get("name") or "",
                model=b.get("model"),
                type=b.get("type"),
                column=b.get("column"),
                options=b.get("options"),
                faq=b.get("faq"),
            )
            for b in t.get("blocks", [])
        ]
        tabs.append(Tab(
            index=t["index"], tab=t["tab"],
            tab_id=t.get("tab_id"), pathname=t.get("pathname"),
            blocks=blocks,
        ))
    _TABS_CACHE = tabs
    return tabs


def get_tab_by_slug(slug: str) -> Tab | None:
    for t in load_tabs():
        if t.slug == slug:
            return t
    return None


def get_tab_by_index(idx: int) -> Tab | None:
    for t in load_tabs():
        if t.index == idx:
            return t
    return None
