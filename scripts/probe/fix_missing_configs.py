"""Re-fetch affiliate configs for tabs where capture was missed.

Tab 1 (臥射預備多) and Tab 20 (同業比較) didn't trigger the affiliate API call
because their configs were already loaded before our per-tab capture buffer reset.
This script navigates directly to those URLs (in a fresh context) to capture them,
and appends to the existing network.json files.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, Response

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

ROOT = Path(__file__).resolve().parents[2]
STATE_FILE = ROOT / ".secrets/storage_state.json"
load_dotenv(ROOT / ".env")

TARGETS = [
    ("01_臥射預備(多)", "https://pro.uanalyze.com.tw/lab/dashboard/tumdpro/tumdpro"),
    ("20_❤️同業比較",  "https://pro.uanalyze.com.tw/lab/dashboard/tumdpro/27004"),
]


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for dir_name, url in TARGETS:
            captured: list[dict] = []

            def on_response(resp: Response) -> None:
                try:
                    if "uanalyze.com.tw" not in (resp.url or ""):
                        return
                    ct = resp.headers.get("content-type", "").lower()
                    if not ("json" in ct or "/api/" in resp.url or "/affiliates/" in resp.url):
                        return
                    entry = {
                        "url": resp.url, "method": resp.request.method,
                        "status": resp.status, "type": ct,
                    }
                    try:
                        body = resp.body()
                        entry["size"] = len(body)
                        if len(body) <= 200_000:
                            entry["body_preview"] = body.decode("utf-8", "replace")
                    except Exception:
                        entry["size"] = -1
                    captured.append(entry)
                except Exception:
                    pass

            ctx = browser.new_context(
                viewport={"width": 1600, "height": 1000},
                storage_state=str(STATE_FILE),
            )
            page = ctx.new_page()
            page.on("response", on_response)
            page.goto(url, wait_until="networkidle", timeout=60_000)
            page.wait_for_timeout(4000)

            tab_dir = ROOT / ".artifacts" / "scan" / dir_name
            existing = json.loads((tab_dir / "network.json").read_text(encoding="utf-8"))
            # merge: append new ones that aren't already present (by url)
            existing_urls = {e["url"] for e in existing}
            added = [e for e in captured if e["url"] not in existing_urls]
            merged = existing + added
            (tab_dir / "network.json").write_text(
                json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(f"{dir_name}: captured {len(captured)} (added {len(added)} new to network.json)")
            ctx.close()

        browser.close()


if __name__ == "__main__":
    main()
