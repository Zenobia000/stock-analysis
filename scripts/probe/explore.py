"""Explore [股泰驛站]分析模組 — click each tab, capture content + screenshot."""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

ROOT = Path(__file__).resolve().parents[2]
STATE_FILE = ROOT / ".secrets/storage_state.json"
OUTPUT = ROOT / ".artifacts" / "explore"
OUTPUT.mkdir(parents=True, exist_ok=True)

load_dotenv(ROOT / ".env")
DASH_URL = os.environ["UANALYZE_DASHBOARD_URL"]


def slug(s: str) -> str:
    s = re.sub(r"[\\/:*?\"<>|]+", "", s).strip()
    return s[:40] or "untitled"


def dismiss_modals(page) -> None:
    for sel in ["button.got-it", "button:has-text('我知道了')", "button.close"]:
        for btn in page.locator(sel).all():
            try:
                if btn.is_visible():
                    btn.click(timeout=1500)
                    page.wait_for_timeout(150)
            except Exception:
                pass


JS_CAPTURE = r"""
() => {
  const visible = e => !!(e.offsetWidth || e.offsetHeight);
  const trim = (s, n=200) => (s || '').replace(/\s+/g,' ').trim().slice(0, n);
  const uniq = arr => [...new Set(arr)];

  const headings = [];
  document.querySelectorAll('h1,h2,h3,h4,h5').forEach(e => {
    if (visible(e)) headings.push({ tag: e.tagName, text: trim(e.innerText, 120) });
  });

  // ua-card / section titles
  const cardTitles = [];
  document.querySelectorAll('.card-title, .ua-card-title, .section-title, .panel-title, .title, .chart-title')
    .forEach(e => {
      if (visible(e)) {
        const t = trim(e.innerText, 120);
        if (t) cardTitles.push(t);
      }
    });

  // Table column headers from ReactTable
  const tableHeaders = [];
  document.querySelectorAll('.ReactTable .rt-th, table thead th, [class*="-headerGroup"] *').forEach(e => {
    if (!visible(e)) return;
    const t = trim(e.innerText, 60);
    if (t && t.length > 0 && t.length < 50) tableHeaders.push(t);
  });

  // Find any 'kpi'/'metric' style labels
  const metricLabels = [];
  document.querySelectorAll('[class*="metric"], [class*="kpi"], [class*="indicator"], .label')
    .forEach(e => {
      if (!visible(e)) return;
      const t = trim(e.innerText, 40);
      if (t && t.length < 30) metricLabels.push(t);
    });

  // Chart svg / canvas count
  const chartCount = document.querySelectorAll('svg.recharts-surface, canvas, .highcharts-container').length;

  // Main content text sample (truncated)
  const main = document.querySelector('main, .main-content, .dashboard-content, .ua-tab-content')
               || document.body;
  const textSample = trim(main.innerText, 1500);

  return {
    url: location.href,
    title: document.title,
    headings,
    cardTitles: uniq(cardTitles),
    tableHeaders: uniq(tableHeaders),
    metricLabels: uniq(metricLabels).slice(0, 40),
    chartCount,
    textSample,
    pageHeight: document.body.scrollHeight,
  };
}
"""


def collect_tabs(page) -> list[str]:
    """Return unique tab names in DOM order."""
    items = page.eval_on_selector_all(
        "li.ua-tab-item",
        "els => els.map(e => (e.innerText || '').trim()).filter(Boolean)",
    )
    seen, out = set(), []
    for t in items:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def click_tab(page, name: str) -> bool:
    """Click a tab by exact visible text. Scroll the tab strip if needed."""
    locator = page.locator(f"li.ua-tab-item:has-text('{name}')").first
    try:
        locator.scroll_into_view_if_needed(timeout=4000)
    except Exception:
        pass
    try:
        locator.click(timeout=8000)
    except Exception as e:
        print(f"  click failed: {e}")
        return False
    return True


def explore() -> None:
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            viewport={"width": 1600, "height": 1000},
            storage_state=str(STATE_FILE),
        )
        page = ctx.new_page()
        page.goto(DASH_URL, wait_until="networkidle", timeout=60_000)
        page.wait_for_timeout(3000)
        dismiss_modals(page)

        tabs = collect_tabs(page)
        print(f"discovered {len(tabs)} tabs: {tabs}")

        for i, name in enumerate(tabs, 1):
            safe = f"{i:02d}_{slug(name)}"
            dir_ = OUTPUT / safe
            dir_.mkdir(parents=True, exist_ok=True)
            print(f"[{i}/{len(tabs)}] {name}")

            ok = click_tab(page, name)
            if not ok:
                # try second time after dismissing modals
                dismiss_modals(page)
                ok = click_tab(page, name)

            # wait for content
            try:
                page.wait_for_load_state("networkidle", timeout=15_000)
            except Exception:
                pass
            page.wait_for_timeout(2500)
            dismiss_modals(page)

            try:
                data = page.evaluate(JS_CAPTURE)
            except Exception as e:
                data = {"error": str(e)}
            data["tab"] = name
            data["index"] = i

            try:
                page.screenshot(path=str(dir_ / "screenshot.png"), full_page=True)
            except Exception as e:
                data["screenshot_error"] = str(e)

            (dir_ / "data.json").write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            results.append({
                "index": i, "tab": name, "dir": safe,
                "url": data.get("url"),
                "title": data.get("title"),
                "headings": [h["text"] for h in data.get("headings", [])][:8],
                "cardTitles": data.get("cardTitles", [])[:10],
                "tableHeaders": data.get("tableHeaders", [])[:15],
                "chartCount": data.get("chartCount"),
                "pageHeight": data.get("pageHeight"),
            })

        (OUTPUT / "index.json").write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"\nsaved {len(results)} tab captures -> {OUTPUT}")
        browser.close()


if __name__ == "__main__":
    t0 = time.time()
    explore()
    print(f"done in {time.time()-t0:.1f}s")
