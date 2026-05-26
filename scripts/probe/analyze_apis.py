"""Aggregate per-tab network.json into a global API inventory.

Output:
  output/analysis/api_catalog.json   # full list (dedup'd by endpoint pattern)
  output/analysis/api_catalog.md     # human-readable summary
  output/analysis/hints_index.md     # all hints, grouped by tab
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse, parse_qs

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

ROOT = Path(__file__).resolve().parents[2]
SCAN_DIR = ROOT / ".artifacts" / "scan"
OUT = ROOT / ".artifacts" / "analysis"
OUT.mkdir(parents=True, exist_ok=True)


def normalize_endpoint(url: str) -> tuple[str, list[str]]:
    """Strip query and replace numeric IDs with :id. Return (pattern, captured_ids)."""
    u = urlparse(url)
    path = u.path
    ids = re.findall(r"/(\d{4,})(?=/|$)", path)
    norm_path = re.sub(r"/\d{4,}(?=/|$)", "/:id", path)
    return f"{u.scheme}://{u.netloc}{norm_path}", ids


def looks_internal_api(url: str) -> bool:
    u = urlparse(url)
    if not u.netloc.endswith("uanalyze.com.tw"):
        return False
    # filter out static html shells and image assets even if json
    if any(seg in u.path for seg in ["/static/", "/_next/static/", "/favicon"]):
        return False
    return True


# stock IDs vary by tab (the dashboard auto-loads a "current stock"); strip them to dedupe endpoints
STOCK_ID_RE = re.compile(r"/(\d{4,6})(?=/|$|\?)")


def main() -> None:
    tabs = sorted(SCAN_DIR.glob("[0-9]*"))
    # endpoint -> { tabs:set, sample_urls:list, methods:set, statuses:set, sizes:list, body_preview:str }
    catalog: dict[str, dict] = defaultdict(lambda: {
        "tabs": set(), "sample_urls": [], "methods": set(),
        "statuses": set(), "sizes": [], "params_seen": set(),
        "body_preview": "", "ids_seen": set(),
    })

    for tab_dir in tabs:
        meta = json.loads((tab_dir / "meta.json").read_text(encoding="utf-8"))
        tab_label = f"{meta['index']:02d} {meta['tab']}"
        net = json.loads((tab_dir / "network.json").read_text(encoding="utf-8"))
        for entry in net:
            url = entry.get("url", "")
            if not looks_internal_api(url):
                continue
            ep, ids = normalize_endpoint(url)
            e = catalog[ep]
            e["tabs"].add(tab_label)
            e["methods"].add(entry.get("method", ""))
            e["statuses"].add(entry.get("status", 0))
            for x in ids:
                e["ids_seen"].add(x)
            sz = entry.get("size", -1)
            if sz >= 0:
                e["sizes"].append(sz)
            if len(e["sample_urls"]) < 3 and url not in e["sample_urls"]:
                e["sample_urls"].append(url)
            q = parse_qs(urlparse(url).query)
            for k in q.keys():
                e["params_seen"].add(k)
            if not e["body_preview"] and entry.get("body_preview"):
                e["body_preview"] = entry["body_preview"][:600]

    out_list = []
    for ep, info in catalog.items():
        out_list.append({
            "endpoint": ep,
            "tab_count": len(info["tabs"]),
            "tabs": sorted(info["tabs"]),
            "methods": sorted(info["methods"]),
            "statuses": sorted(info["statuses"]),
            "params": sorted(info["params_seen"]),
            "ids_seen": sorted(info["ids_seen"]),
            "sample_urls": info["sample_urls"],
            "avg_size": int(sum(info["sizes"])/len(info["sizes"])) if info["sizes"] else None,
            "body_preview": info["body_preview"],
        })
    out_list.sort(key=lambda e: (-e["tab_count"], e["endpoint"]))

    (OUT / "api_catalog.json").write_text(
        json.dumps(out_list, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # ---- markdown report ----
    lines = []
    lines.append(f"# API Endpoint Catalog\n")
    lines.append(f"Total distinct endpoints: **{len(out_list)}**\n")
    # group by host
    by_host: dict[str, list[dict]] = defaultdict(list)
    for e in out_list:
        host = urlparse(e["endpoint"]).netloc
        by_host[host].append(e)
    for host in sorted(by_host):
        lines.append(f"## Host: `{host}` ({len(by_host[host])} endpoints)\n")
        lines.append("| # | Endpoint | Methods | Tabs Using | Avg Size | IDs Seen |")
        lines.append("|---|----------|---------|------------|----------|----------|")
        for i, e in enumerate(by_host[host], 1):
            ep_short = e["endpoint"].replace(f"https://{host}", "")
            size = f"{e['avg_size']:,}" if e['avg_size'] else "-"
            ids = ",".join(e["ids_seen"][:5]) + ("…" if len(e["ids_seen"]) > 5 else "")
            lines.append(
                f"| {i} | `{ep_short}` | {'/'.join(e['methods'])} | {e['tab_count']} | {size} | {ids or '-'} |"
            )
        lines.append("")
    lines.append("\n## Endpoint details\n")
    for i, e in enumerate(out_list, 1):
        ep_short = e["endpoint"].replace("https://pro.uanalyze.com.tw", "")
        lines.append(f"### {i}. `{ep_short}`\n")
        lines.append(f"- methods: `{', '.join(e['methods'])}`")
        lines.append(f"- statuses: `{', '.join(map(str, e['statuses']))}`")
        lines.append(f"- avg size: `{e['avg_size']:,}` bytes" if e['avg_size'] else "- avg size: unknown")
        if e["params"]:
            lines.append(f"- query params: `{', '.join(e['params'])}`")
        lines.append(f"- used by {e['tab_count']} tab(s):")
        for t in e["tabs"]:
            lines.append(f"  - {t}")
        if e["sample_urls"]:
            lines.append(f"- sample url:\n  ```\n  {e['sample_urls'][0]}\n  ```")
        if e["body_preview"]:
            preview = e["body_preview"].replace("\n", " ")[:300]
            lines.append(f"- body preview: `{preview}…`")
        lines.append("")
    (OUT / "api_catalog.md").write_text("\n".join(lines), encoding="utf-8")

    # ---- hints index ----
    h_lines = ["# All Hints / Tooltips (collected from DOM)\n"]
    for tab_dir in tabs:
        meta = json.loads((tab_dir / "meta.json").read_text(encoding="utf-8"))
        hints = json.loads((tab_dir / "hints.json").read_text(encoding="utf-8"))
        if not hints:
            continue
        h_lines.append(f"## {meta['index']:02d} {meta['tab']}\n")
        seen = set()
        for h in hints:
            txt = h.get("text", "").strip()
            if not txt or txt in seen:
                continue
            seen.add(txt)
            ctx = h.get("context", "").strip()
            if ctx and ctx != txt:
                h_lines.append(f"- **{ctx[:30]}** — {txt}")
            else:
                h_lines.append(f"- {txt}")
        h_lines.append("")
    (OUT / "hints_index.md").write_text("\n".join(h_lines), encoding="utf-8")

    print(f"distinct endpoints: {len(out_list)}")
    print(f"wrote {OUT/'api_catalog.json'}")
    print(f"wrote {OUT/'api_catalog.md'}")
    print(f"wrote {OUT/'hints_index.md'}")


if __name__ == "__main__":
    main()
