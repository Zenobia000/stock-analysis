"""Audit column-label mapping coverage across all dataTable cronjob payloads.

For each (model, type) in blocks_per_tab.json where type='dataTable',
look up the cached payload (1101) and report:
  - body shape (row-major / column-major / other)
  - column keys observed
  - mapping resolved via the same logic as data_table._label_map_from
  - any keys that fall through (no mapping → user sees raw70004 etc.)
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache"
INV = ROOT / "output/analysis/blocks_per_tab.json"


def _safe_filename(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._/-]+", "_", s).strip("_").replace("/", "_")


def cache_path(model: str, stock_id: str = "1101") -> Path:
    url = f"cronjob.uanalyze.com.tw/data_fetch/api/{model}/{stock_id}"
    return CACHE_DIR / f"{_safe_filename(url)}.json"


def label_map_from(top_data: dict) -> dict[str, str]:
    out: dict[str, str] = {}
    ct = top_data.get("column_title")
    if isinstance(ct, list):
        for item in ct:
            if isinstance(item, dict):
                for k, v in item.items():
                    if isinstance(v, str):
                        out[k] = v
    for container_key in ["display", "meta", "schema", "columns"]:
        c = top_data.get(container_key)
        if isinstance(c, dict):
            for k, v in c.items():
                if isinstance(v, dict) and v.get("ChineseAccount"):
                    out.setdefault(k, v["ChineseAccount"])
    return out


def classify(body) -> str:
    if isinstance(body, list) and body and isinstance(body[0], dict):
        return "row-major"
    if isinstance(body, dict) and body:
        if any(isinstance(v, dict) and ("Data" in v or "ChineseAccount" in v) for v in body.values()):
            return "column-major"
        return "dict-other"
    return "empty/other"


def audit():
    inv = json.loads(INV.read_text(encoding="utf-8"))
    rows = []
    for tab in inv if isinstance(inv, list) else inv.get("tabs", []):
        for b in tab.get("blocks", []):
            if b.get("type") != "dataTable":
                continue
            rows.append({
                "tab_idx": tab.get("index"),
                "tab_name": tab.get("name", ""),
                "block_name": b.get("name", ""),
                "model": b.get("model") or "",
            })

    print(f"dataTable blocks: {len(rows)}")
    print()

    missing_cache = []
    by_status = {"ok-row": 0, "ok-col": 0, "partial-row": 0, "no-mapping-row": 0, "non-tabular": 0, "no-cache": 0}

    for r in rows:
        model = r["model"]
        cp = cache_path(model)
        if not cp.exists():
            by_status["no-cache"] += 1
            missing_cache.append((r["tab_idx"], model, r["block_name"]))
            continue
        try:
            raw = json.loads(cp.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"  [{r['tab_idx']:>2}] {model}: load fail {e}")
            continue
        top_data = raw.get("data", {})
        body = top_data.get("data")
        shape = classify(body)

        if shape == "row-major":
            cols = list(body[0].keys())
            lm = label_map_from(top_data)
            mapped = [c for c in cols if c in lm]
            unmapped = [c for c in cols if c not in lm and c != "row_title_center"]
            # treat row_title_center as known "期別" header
            if unmapped:
                if mapped:
                    status = "partial-row"
                else:
                    status = "no-mapping-row"
                print(f"  [{r['tab_idx']:>2}] {model:<40} shape={shape:<11} "
                      f"mapped={len(mapped)}/{len(cols)-1} unmapped={unmapped}")
            else:
                status = "ok-row"
            by_status[status] += 1
        elif shape == "column-major":
            by_status["ok-col"] += 1
        else:
            by_status["non-tabular"] += 1
            print(f"  [{r['tab_idx']:>2}] {model:<40} shape={shape}")

    print()
    print("=== summary ===")
    for k, v in by_status.items():
        print(f"  {k:<18} {v}")
    if missing_cache:
        print()
        print(f"no-cache models ({len(missing_cache)}):")
        for t, m, n in missing_cache:
            print(f"  tab {t:>2} {m:<40} {n}")


if __name__ == "__main__":
    audit()
