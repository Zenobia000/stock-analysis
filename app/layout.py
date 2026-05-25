"""Tab + block layout loader.

Reads pre-captured layouts from output/analysis/blocks_per_tab.json
(faster than hitting live API on every page load) and exposes a structured view.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCKS_FILE = ROOT / "output" / "analysis" / "blocks_per_tab.json"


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
    def col_class(self) -> str:
        """Convert uanalyze column class to Bootstrap 12-grid wide hint."""
        if not self.column:
            return "col-12"
        m = self.column
        # Common patterns: "md-12" / "md-6" / "col-xs-12 col-sm-6 col-md-4"
        if "md-12" in m or "col-12" in m:
            return "col-12"
        if "md-8" in m:
            return "col-12 col-md-8"
        if "md-6" in m or "col-sm-6" in m:
            return "col-12 col-md-6"
        if "md-4" in m:
            return "col-12 col-md-4"
        return "col-12"


@dataclass
class Tab:
    index: int
    tab: str
    tab_id: str | int | None
    pathname: str | None
    blocks: list[Block] = field(default_factory=list)

    @property
    def slug(self) -> str:
        """URL-safe identifier (used in route /tab/{slug})."""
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
            f"{BLOCKS_FILE} not found — run `poetry run python scripts/extract_blocks.py`"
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
