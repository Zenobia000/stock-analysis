"""Extract block inventory from affiliate config responses.

For each tab, parse the /user/laboratories/tumdpro/affiliates/* response,
list all blocks (products[]), and cross-reference with cronjob endpoints
actually called to verify model->endpoint mapping.

Output:
  data/blocks_per_tab.json             # runtime input — read by api.core.layout
  .artifacts/analysis/blocks_per_tab.md            # human report (artifact)
  .artifacts/analysis/dataset_endpoint_map.json    # model -> {endpoint, blocks_using, sample_size}
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

ROOT = Path(__file__).resolve().parents[2]
SCAN_DIR = ROOT / ".artifacts" / "scan"
DATA_DIR = ROOT / "data"
ANALYSIS_DIR = ROOT / ".artifacts" / "analysis"
DATA_DIR.mkdir(parents=True, exist_ok=True)
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)


def parse_affiliate(body: str) -> dict | None:
    try:
        j = json.loads(body)
    except Exception:
        return None
    if isinstance(j.get("data"), dict):
        return j["data"]
    return None


def cronjob_dataset_name(url: str) -> str | None:
    """Extract <DatasetName> from /data_fetch/api[_user]/<DatasetName>/[stockId]."""
    u = urlparse(url)
    if "cronjob.uanalyze.com.tw" not in u.netloc:
        return None
    m = re.match(r"/data_fetch/api(?:_user)?/([^/]+)", u.path)
    return m.group(1) if m else None


def main() -> None:
    tabs = sorted(SCAN_DIR.glob("[0-9]*"))
    per_tab = []
    # model -> endpoint, # of blocks using it, total tabs, list of (tab, block_name)
    model_map: dict[str, dict] = defaultdict(lambda: {
        "endpoint_pattern": None,
        "users": [],
        "first_seen_size": None,
    })

    for tab_dir in tabs:
        meta = json.loads((tab_dir / "meta.json").read_text(encoding="utf-8"))
        net = json.loads((tab_dir / "network.json").read_text(encoding="utf-8"))
        # find the affiliate config response
        cfg = None
        for e in net:
            url = e.get("url", "")
            if "/user/laboratories/tumdpro/affiliates/" in url:
                cfg = parse_affiliate(e.get("body_preview") or "")
                if cfg:
                    break

        # collect data endpoints actually hit in this tab
        called_datasets: dict[str, dict] = {}
        for e in net:
            ds = cronjob_dataset_name(e.get("url", ""))
            if ds:
                called_datasets[ds] = {
                    "url": e.get("url"),
                    "size": e.get("size"),
                }

        # parse blocks from config
        blocks = []
        if cfg:
            for p in cfg.get("products", []) or []:
                model = p.get("model")
                blocks.append({
                    "sort": p.get("sort"),
                    "name": p.get("name"),
                    "model": model,
                    "type": p.get("single_type"),
                    "column": p.get("column"),
                    "options": p.get("single_options"),
                    "faq": p.get("faq"),
                    "category": p.get("category"),
                    "called": model in called_datasets,
                    "endpoint": called_datasets.get(model, {}).get("url"),
                    "size": called_datasets.get(model, {}).get("size"),
                })
                if model:
                    info = model_map[model]
                    info["users"].append({
                        "tab": f"{meta['index']:02d} {meta['tab']}",
                        "block": p.get("name"),
                        "type": p.get("single_type"),
                    })
                    if model in called_datasets:
                        info["endpoint_pattern"] = (
                            info["endpoint_pattern"]
                            or _pattern(called_datasets[model]["url"])
                        )
                        if info["first_seen_size"] is None:
                            info["first_seen_size"] = called_datasets[model]["size"]

        # also note any cronjob calls NOT matched to a block (might be helpers / multi-fetches)
        block_models = {b["model"] for b in blocks if b["model"]}
        extra = [
            {"dataset": ds, "url": info["url"], "size": info["size"]}
            for ds, info in called_datasets.items()
            if ds not in block_models
        ]

        per_tab.append({
            "index": meta["index"],
            "tab": meta["tab"],
            "tab_id": cfg.get("id") if cfg else None,
            "pathname": cfg.get("pathname") if cfg else None,
            "block_count": len(blocks),
            "blocks": blocks,
            "called_dataset_count": len(called_datasets),
            "unmatched_datasets": extra,
        })

    # blocks_per_tab.json is runtime input; everything else goes to .artifacts/analysis/
    (DATA_DIR / "blocks_per_tab.json").write_text(
        json.dumps(per_tab, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (ANALYSIS_DIR / "dataset_endpoint_map.json").write_text(
        json.dumps(model_map, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # markdown report
    lines = ["# Block Inventory per Tab\n"]
    total_blocks = sum(t["block_count"] for t in per_tab)
    lines.append(f"**{len(per_tab)}** tabs · **{total_blocks}** total blocks · "
                 f"**{len(model_map)}** distinct dataset models\n")
    for t in per_tab:
        lines.append(f"## {t['index']:02d}. {t['tab']}  "
                     f"(pathname=`{t['pathname']}`, id={t['tab_id']})\n")
        lines.append(f"Blocks: **{t['block_count']}** · "
                     f"Cronjob calls: **{t['called_dataset_count']}**")
        if t["unmatched_datasets"]:
            unmatched = [d["dataset"] for d in t["unmatched_datasets"]]
            lines.append(f"Unmatched datasets (called but not in config): `{', '.join(unmatched)}`")
        if not t["blocks"]:
            lines.append("\n*(no blocks parsed from config)*\n")
            continue
        lines.append("\n| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |")
        lines.append("|------|------------|-----------------|------|--------|--------|------|-----|")
        for b in sorted(t["blocks"], key=lambda x: int(x.get("sort") or 0)):
            called = "✓" if b["called"] else "—"
            size = f"{b['size']:,}" if b.get("size") else "-"
            faq = "✓" if b.get("faq") else "-"
            col = (b.get("column") or "").replace("col-xs-12 col-sm-12 col-md-", "md-")
            lines.append(
                f"| {b['sort']} | {b['name']} | `{b['model']}` | {b['type']} | {col} | {called} | {size} | {faq} |"
            )
        lines.append("")
    (ANALYSIS_DIR / "blocks_per_tab.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"tabs={len(per_tab)}  total_blocks={total_blocks}  distinct_models={len(model_map)}")
    print(f"wrote {DATA_DIR/'blocks_per_tab.json'}")
    print(f"wrote {ANALYSIS_DIR/'blocks_per_tab.md'}")


def _pattern(url: str) -> str:
    u = urlparse(url)
    path = re.sub(r"/\d{4,}(?=/|$)", "/:id", u.path)
    return f"{u.scheme}://{u.netloc}{path}"


if __name__ == "__main__":
    main()
