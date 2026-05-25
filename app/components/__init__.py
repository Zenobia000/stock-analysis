"""Component registry — maps block type to renderer.

Each renderer receives (block, stock_id, client) and returns HTML.
"""
from __future__ import annotations

from typing import Callable

from app.layout import Block

Renderer = Callable[[Block, str, "app.client.UanalyzeClient"], str]  # type: ignore[name-defined]

_REGISTRY: dict[str, Renderer] = {}


def register(name: str):
    def deco(fn: Renderer) -> Renderer:
        _REGISTRY[name] = fn
        return fn
    return deco


def get_renderer(name: str | None) -> Renderer:
    if name and name in _REGISTRY:
        return _REGISTRY[name]
    return _REGISTRY["__placeholder__"]


def known_types() -> list[str]:
    return sorted(k for k in _REGISTRY if not k.startswith("_"))


# Importing the modules registers their renderers as a side effect.
from app.components import placeholder  # noqa: F401,E402
from app.components import chart  # noqa: F401,E402
from app.components import data_table  # noqa: F401,E402
from app.components import content  # noqa: F401,E402
from app.components import combo_chart  # noqa: F401,E402
from app.components import stock_comparison  # noqa: F401,E402
from app.components import kline  # noqa: F401,E402
from app.components import event_kline  # noqa: F401,E402
from app.components import news  # noqa: F401,E402
from app.components import company_info  # noqa: F401,E402
from app.components import chip  # noqa: F401,E402
from app.components import score  # noqa: F401,E402
from app.components import filter_table  # noqa: F401,E402
from app.components import radar  # noqa: F401,E402
from app.components import misc  # noqa: F401,E402
