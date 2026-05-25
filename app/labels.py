"""Shared label-mapping and value-formatting helpers.

uanalyze cronjob endpoints encode columns by opaque codes like `raw70004`,
`ua90050_xbrl`, `IS0001_1_combo`, etc. The human-readable Chinese label lives
in one of several sibling fields:

  * `column_title` — list of single-key dicts: `[{"raw70004": "月營收(千元)"}, ...]`
  * `display` / `meta` / `schema` / `columns` — dict keyed by code, value has
    a `ChineseAccount` field
  * series dict itself — when iterating `data.data`, each series carries its
    own `ChineseAccount` / `EnglishAccount` / `UnitRef`

This module centralises extraction so dataTable / chart / comboChart all
present the same labels (referenced from WBS 3.6.5).
"""
from __future__ import annotations

from typing import Any, Mapping

# Columns whose code is itself a well-known role rather than a data series.
ROLE_LABELS: dict[str, str] = {
    "row_title_center": "期別",
    "row_title_left": "期別",
    "row_title_right": "期別",
    "row_title": "期別",
}


def extract_label_map(top_data: Mapping[str, Any] | None) -> dict[str, str]:
    """Return {code: chinese-label} merged from every known metadata location.

    `top_data` is the inner `data` dict of a cronjob response (i.e.
    `payload["data"]` for the common envelope `{status, state, data, ...}`).
    """
    out: dict[str, str] = dict(ROLE_LABELS)
    if not isinstance(top_data, Mapping):
        return out

    ct = top_data.get("column_title")
    if isinstance(ct, list):
        for item in ct:
            if isinstance(item, Mapping):
                for k, v in item.items():
                    if isinstance(v, str) and v:
                        out[k] = v

    for container_key in ("display", "meta", "schema", "columns"):
        c = top_data.get(container_key)
        if isinstance(c, Mapping):
            for k, v in c.items():
                if isinstance(v, Mapping):
                    label = v.get("ChineseAccount") or v.get("EnglishAccount")
                    if isinstance(label, str) and label:
                        out.setdefault(k, label)

    # Series dict itself: when each series has ChineseAccount, expose it too.
    inner = top_data.get("data")
    if isinstance(inner, Mapping):
        for k, v in inner.items():
            if isinstance(v, Mapping):
                label = v.get("ChineseAccount") or v.get("EnglishAccount")
                if isinstance(label, str) and label:
                    out.setdefault(k, label)

    return out


def label_for(code: str, label_map: Mapping[str, str]) -> str:
    """Look up a label, falling back to the raw code."""
    return label_map.get(code, code)


def period_display(p: Any) -> str:
    """Compact display for period keys: 2024Q1 → 24Q1, 202404 → 24/04."""
    s = str(p)
    if len(s) == 6 and s[:4].isdigit() and s[4] == "Q":
        return s[2:]
    if len(s) == 6 and s.isdigit():
        return f"{s[2:4]}/{s[4:6]}"
    return s


def fmt_value(v: Any) -> str:
    """Format a numeric cell value for table display."""
    if v is None or v == "":
        return "-"
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return str(v)
    if abs(fv) >= 1000 and fv == int(fv):
        return f"{int(fv):,}"
    if abs(fv) >= 1000:
        return f"{fv:,.0f}"
    if fv == int(fv):
        return f"{int(fv)}"
    return f"{fv:.2f}"
