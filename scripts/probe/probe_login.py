"""Probe login page — try several candidate URLs, dump form structure."""
from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / ".artifacts" / "probe"
OUTPUT.mkdir(parents=True, exist_ok=True)

load_dotenv(ROOT / ".env")
DASH_URL = os.environ["UANALYZE_DASHBOARD_URL"]

CANDIDATES = [
    "https://pro.uanalyze.com.tw/",
    "https://pro.uanalyze.com.tw/lab/",
    "https://uanalyze.com.tw/",
    "https://uanalyze.com.tw/login",
    DASH_URL,  # may redirect to login when unauth'd
]


def probe(page, url: str) -> dict:
    try:
        page.goto(url, wait_until="networkidle", timeout=45_000)
    except Exception as e:
        return {"requested": url, "error": str(e)}
    page.wait_for_timeout(1500)
    inputs = page.eval_on_selector_all(
        "input",
        """els => els.map(e => ({
            name: e.name, id: e.id, type: e.type,
            placeholder: e.placeholder, autocomplete: e.autocomplete,
            visible: !!(e.offsetWidth || e.offsetHeight)
        }))""",
    )
    buttons = page.eval_on_selector_all(
        "button, [role=button], a.btn, input[type=submit]",
        """els => els.map(e => ({
            tag: e.tagName, text: (e.innerText || e.value || '').trim().slice(0,60),
            type: e.type, id: e.id, cls: (e.className||'').slice(0,80)
        }))""",
    )
    links = page.eval_on_selector_all(
        "a",
        """els => els.slice(0,40).map(a => ({
            text: (a.innerText||'').trim().slice(0,40),
            href: a.href
        })).filter(x => x.text)""",
    )
    return {
        "requested": url,
        "final_url": page.url,
        "title": page.title(),
        "inputs": inputs,
        "buttons": buttons,
        "links": links,
    }


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        results = []
        for i, url in enumerate(CANDIDATES):
            r = probe(page, url)
            results.append(r)
            try:
                page.screenshot(path=str(OUTPUT / f"probe_{i:02d}.png"), full_page=True)
            except Exception:
                pass
            print(f"--- {url}")
            print(json.dumps(r, ensure_ascii=False, indent=2)[:1500])
        (OUTPUT / "probe_all.json").write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        browser.close()


if __name__ == "__main__":
    main()
