"""Probe dashboard structure — dump nav items, tabs, headings."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

ROOT = Path(__file__).resolve().parents[2]
STATE_FILE = ROOT / ".secrets/storage_state.json"
OUTPUT = ROOT / ".artifacts" / "probe"
OUTPUT.mkdir(parents=True, exist_ok=True)

load_dotenv(ROOT / ".env")
DASH_URL = os.environ["UANALYZE_DASHBOARD_URL"]


def dismiss_modals(page) -> None:
    for sel in ["button.got-it", "button:has-text('我知道了')", "button.close"]:
        for btn in page.locator(sel).all():
            try:
                if btn.is_visible():
                    btn.click(timeout=1500)
                    page.wait_for_timeout(200)
            except Exception:
                pass


JS_DUMP = r"""
() => {
  const visible = e => !!(e.offsetWidth || e.offsetHeight);
  const trim = (s, n=80) => (s || '').replace(/\s+/g,' ').trim().slice(0, n);

  // Generic 'tab-like' candidates
  const tabSelectors = [
    '[role=tab]', '.nav-item', '.nav-link', '.tab', '.tabs li', '.tab-item',
    '[class*="Tab"]', '[class*="tab-"]', '.menu-item', '.sidebar a', '.sidebar li',
    'aside a', 'nav a', 'nav button', '.module-tab', '.dashboard-tab',
  ];
  const seen = new Set();
  const tabs = [];
  for (const sel of tabSelectors) {
    document.querySelectorAll(sel).forEach(e => {
      if (!visible(e)) return;
      const t = trim(e.innerText);
      if (!t) return;
      const key = sel + '|' + t + '|' + e.tagName;
      if (seen.has(key)) return;
      seen.add(key);
      tabs.push({
        selector: sel,
        tag: e.tagName,
        text: t,
        cls: trim(e.className || '', 120),
        href: e.href || null,
        rect: { x: Math.round(e.getBoundingClientRect().x), y: Math.round(e.getBoundingClientRect().y) },
      });
    });
  }

  // Sidebar / left navigation specific dump
  const leftCol = [];
  document.querySelectorAll('aside *, .sidebar *, .side-nav *, .left-menu *').forEach(e => {
    if (!visible(e)) return;
    if (!['A','LI','BUTTON','SPAN','DIV'].includes(e.tagName)) return;
    const txt = trim(e.innerText, 60);
    if (txt && txt.length < 40) {
      leftCol.push({ tag: e.tagName, text: txt, cls: trim(e.className || '', 80) });
    }
  });

  // Headings on the page
  const headings = [];
  document.querySelectorAll('h1, h2, h3, h4').forEach(e => {
    if (visible(e)) headings.push({ tag: e.tagName, text: trim(e.innerText, 100) });
  });

  // All distinct visible anchor hrefs under main
  const links = [];
  document.querySelectorAll('a[href]').forEach(a => {
    if (!visible(a)) return;
    const href = a.href;
    if (!href || href.startsWith('javascript:')) return;
    links.push({ text: trim(a.innerText, 60), href });
  });

  return {
    url: location.href,
    title: document.title,
    tabs, leftCol, headings,
    linkCount: links.length,
    sampleLinks: links.slice(0, 60),
  };
}
"""


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            viewport={"width": 1440, "height": 900},
            storage_state=str(STATE_FILE),
        )
        page = ctx.new_page()
        page.goto(DASH_URL, wait_until="networkidle", timeout=60_000)
        page.wait_for_timeout(3000)
        dismiss_modals(page)
        page.wait_for_timeout(1000)

        dump = page.evaluate(JS_DUMP)
        page.screenshot(path=str(OUTPUT / "dashboard_full.png"), full_page=True)
        (OUTPUT / "dashboard.html").write_text(page.content(), encoding="utf-8")
        (OUTPUT / "dashboard_dump.json").write_text(
            json.dumps(dump, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(dump, ensure_ascii=False, indent=2)[:6000])
        browser.close()


if __name__ == "__main__":
    main()
