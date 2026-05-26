"""Deep scan all tabs — capture network XHRs, full DOM, hints, tables.

Output per tab:
  output/scan/NN_<name>/
    network.json    # all XHR/fetch with url/method/status/size
    hints.json      # tooltip-like elements & info icons
    tables.json     # full table rows (up to N)
    content.html    # main content innerHTML (truncated)
    text.txt        # full visible text
    screenshot.png  # full-page
    meta.json       # url, title, scroll height, counts
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, Response

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

ROOT = Path(__file__).resolve().parents[2]
STATE_FILE = ROOT / ".secrets/storage_state.json"
OUT = ROOT / ".artifacts" / "scan"
OUT.mkdir(parents=True, exist_ok=True)

load_dotenv(ROOT / ".env")
DASH_URL = os.environ["UANALYZE_DASHBOARD_URL"]

# response body size cap (per response) we save raw JSON for
RESP_SAVE_BYTES_MAX = 200_000
# don't save bodies for these content types
SKIP_TYPES_RE = re.compile(r"image/|font/|text/css|javascript|html")


def slug(s: str) -> str:
    s = re.sub(r"[\\/:*?\"<>|\s]+", "_", s).strip("_")
    return s[:40] or "untitled"


def dismiss_modals(page) -> None:
    for sel in ["button.got-it", "button:has-text('我知道了')", "button.close"]:
        for btn in page.locator(sel).all():
            try:
                if btn.is_visible():
                    btn.click(timeout=1200)
                    page.wait_for_timeout(150)
            except Exception:
                pass


JS_EXTRACT = r"""
() => {
  const visible = e => !!(e.offsetWidth || e.offsetHeight);
  const trim = (s, n=400) => (s || '').replace(/\s+/g,' ').trim().slice(0, n);

  // ---- HINTS: anything that smells like a tooltip / info icon ----
  const hintSelectors = [
    '[title]:not([title=""])',
    '[data-tip]', '[data-tooltip]', '[data-original-title]',
    '.tooltip', '.tooltip-inner', '.hint', '.help', '.help-icon',
    '.info', '.info-icon', '.ua-info', '.ua-hint',
    '[class*="info"][class*="icon"]', '[class*="hint"]',
    'i.fa-info-circle', 'i.fa-question-circle', '.qmark',
  ];
  const hints = [];
  const seen = new Set();
  for (const sel of hintSelectors) {
    document.querySelectorAll(sel).forEach(e => {
      const text = trim(
        e.getAttribute('title') || e.getAttribute('data-tip')
        || e.getAttribute('data-tooltip') || e.getAttribute('data-original-title')
        || e.innerText || '', 600
      );
      if (!text) return;
      // nearby context: closest header/label
      let ctx = '';
      let p = e.parentElement;
      for (let i=0; i<4 && p; i++) {
        const t = trim(p.innerText || '', 80);
        if (t && t !== text) { ctx = t; break; }
        p = p.parentElement;
      }
      const key = sel + '|' + text + '|' + ctx;
      if (seen.has(key)) return;
      seen.add(key);
      hints.push({ selector: sel, text, context: ctx });
    });
  }

  // ---- HEADINGS (full hierarchy) ----
  const headings = [];
  document.querySelectorAll('h1,h2,h3,h4,h5,h6').forEach(e => {
    if (visible(e)) headings.push({ tag: e.tagName, text: trim(e.innerText, 200) });
  });

  // ---- CARD / SECTION TITLES ----
  const cardTitles = [];
  document.querySelectorAll(
    '.card-title, .ua-card-title, .section-title, .panel-title, .title, .chart-title, .block-title'
  ).forEach(e => {
    if (visible(e)) {
      const t = trim(e.innerText, 200);
      if (t) cardTitles.push(t);
    }
  });

  // ---- CHART CONTAINERS ----
  const charts = [];
  document.querySelectorAll(
    '.recharts-wrapper, .highcharts-container, canvas, svg.recharts-surface, [class*="chart"]'
  ).forEach(e => {
    if (!visible(e)) return;
    // title from nearest text
    let title = '';
    let p = e;
    for (let i=0; i<5 && p; i++) {
      const tEl = p.querySelector?.('.title, .chart-title, .card-title');
      if (tEl) { title = trim(tEl.innerText, 100); break; }
      p = p.parentElement;
    }
    charts.push({
      cls: trim(e.className || '', 100),
      tag: e.tagName,
      title,
      w: Math.round(e.getBoundingClientRect().width),
      h: Math.round(e.getBoundingClientRect().height),
    });
  });

  // ---- TABLES (full data; React-Table & native) ----
  const tables = [];
  // ReactTable
  document.querySelectorAll('.ReactTable').forEach(rt => {
    if (!visible(rt)) return;
    const headers = [...rt.querySelectorAll('.rt-th')]
      .map(th => trim(th.innerText, 80)).filter(Boolean);
    const rows = [...rt.querySelectorAll('.rt-tr-group, .rt-tr')]
      .slice(0, 50)
      .map(tr => [...tr.querySelectorAll('.rt-td')].map(td => trim(td.innerText, 200)))
      .filter(r => r.length > 0);
    if (headers.length || rows.length) tables.push({ kind: 'ReactTable', headers, rows });
  });
  // native table
  document.querySelectorAll('table').forEach(t => {
    if (!visible(t)) return;
    const headers = [...t.querySelectorAll('thead th, thead td')]
      .map(th => trim(th.innerText, 80)).filter(Boolean);
    const rows = [...t.querySelectorAll('tbody tr')]
      .slice(0, 50)
      .map(tr => [...tr.querySelectorAll('td')].map(td => trim(td.innerText, 200)));
    if (headers.length || rows.length) tables.push({ kind: 'table', headers, rows });
  });

  // ---- FORM CONTROLS (filters / dropdowns / inputs) ----
  const controls = [];
  document.querySelectorAll('select, input, .ua-select, .dropdown, [role="combobox"]').forEach(e => {
    if (!visible(e)) return;
    const label = e.getAttribute('aria-label') || e.getAttribute('placeholder')
                  || e.getAttribute('name') || '';
    let nearby = '';
    let p = e.parentElement;
    for (let i=0; i<3 && p; i++) {
      const lab = p.querySelector?.('label, .label');
      if (lab) { nearby = trim(lab.innerText, 50); break; }
      p = p.parentElement;
    }
    let options = [];
    if (e.tagName === 'SELECT') {
      options = [...e.options].slice(0, 30).map(o => o.text);
    }
    controls.push({
      tag: e.tagName, type: e.type || '', label, nearby, options,
      cls: trim(e.className || '', 80),
    });
  });

  // ---- MAIN CONTENT TEXT (full visible text from main area) ----
  const main = document.querySelector(
    '.dashboard-content, .ua-tab-content, main, .main-content'
  ) || document.body;
  const text = (main.innerText || '').slice(0, 30000);
  const html = (main.innerHTML || '').slice(0, 200000);

  return {
    url: location.href,
    title: document.title,
    pageHeight: document.body.scrollHeight,
    headings, cardTitles, charts, tables, controls,
    hintCount: hints.length,
    hints,
    text, html,
  };
}
"""


def is_api_response(resp: Response) -> bool:
    """Filter to data-bearing responses (XHR/fetch JSON)."""
    try:
        ct = (resp.headers.get("content-type") or "").lower()
    except Exception:
        ct = ""
    if SKIP_TYPES_RE.search(ct):
        return False
    if "json" in ct:
        return True
    # Some APIs return text/plain or no content-type; check URL pattern
    u = resp.url
    return any(k in u for k in ["/api/", "/data/", "/graphql", "/query", "data."])


def collect_tabs(page) -> list[str]:
    items = page.eval_on_selector_all(
        "li.ua-tab-item",
        "els => els.map(e => (e.innerText || '').trim()).filter(Boolean)",
    )
    seen, out = set(), []
    for t in items:
        if t not in seen:
            seen.add(t); out.append(t)
    return out


def scroll_all(page) -> None:
    """Scroll to bottom in chunks to trigger lazy loading."""
    page.evaluate(
        r"""async () => {
          await new Promise(r => {
            let y = 0;
            const step = 800;
            const max = document.body.scrollHeight;
            const iv = setInterval(() => {
              y += step;
              window.scrollTo(0, y);
              if (y > max + 1000) { clearInterval(iv); r(); }
            }, 150);
          });
        }"""
    )
    page.wait_for_timeout(500)
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(300)


def click_tab(page, name: str) -> bool:
    loc = page.locator(f"li.ua-tab-item:has-text('{name}')").first
    try:
        loc.scroll_into_view_if_needed(timeout=4000)
    except Exception:
        pass
    try:
        loc.click(timeout=8000)
        return True
    except Exception as e:
        print(f"  click failed: {e}")
        return False


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            viewport={"width": 1600, "height": 1000},
            storage_state=str(STATE_FILE),
        )
        page = ctx.new_page()

        # ---- network capture ----
        captured: list[dict] = []
        # response bodies indexed by url-hash so we can save selected ones
        saved_bodies: dict[str, dict] = {}

        def on_response(resp: Response) -> None:
            try:
                if not is_api_response(resp):
                    return
                entry = {
                    "url": resp.url,
                    "method": resp.request.method,
                    "status": resp.status,
                    "type": resp.headers.get("content-type", ""),
                }
                # try to save body (some endpoints might be huge — skip if so)
                try:
                    body = resp.body()
                    entry["size"] = len(body)
                    if len(body) <= RESP_SAVE_BYTES_MAX:
                        try:
                            entry["body_preview"] = body[:RESP_SAVE_BYTES_MAX].decode("utf-8", "replace")
                        except Exception:
                            pass
                except Exception:
                    entry["size"] = -1
                captured.append(entry)
            except Exception:
                pass

        page.on("response", on_response)

        page.goto(DASH_URL, wait_until="networkidle", timeout=60_000)
        page.wait_for_timeout(4000)
        dismiss_modals(page)
        page.wait_for_timeout(1000)
        # wait until tab strip is rendered
        try:
            page.wait_for_selector("li.ua-tab-item", timeout=15_000)
        except Exception:
            page.screenshot(path=str(OUT / "_no_tabs.png"), full_page=True)
            (OUT / "_no_tabs.html").write_text(page.content(), encoding="utf-8")
            print(f"WARN: no tab strip; url={page.url}")

        tabs = collect_tabs(page)
        print(f"discovered {len(tabs)} tabs (url={page.url})")

        for i, name in enumerate(tabs, 1):
            safe = f"{i:02d}_{slug(name)}"
            dir_ = OUT / safe
            dir_.mkdir(parents=True, exist_ok=True)
            print(f"[{i}/{len(tabs)}] {name}")

            # reset network buffer for this tab
            captured.clear()

            if not click_tab(page, name):
                dismiss_modals(page)
                click_tab(page, name)

            try:
                page.wait_for_load_state("networkidle", timeout=20_000)
            except Exception:
                pass
            page.wait_for_timeout(2000)
            dismiss_modals(page)
            scroll_all(page)
            try:
                page.wait_for_load_state("networkidle", timeout=10_000)
            except Exception:
                pass
            page.wait_for_timeout(1500)

            try:
                data = page.evaluate(JS_EXTRACT)
            except Exception as e:
                data = {"error": str(e)}

            # write per-tab artifacts
            (dir_ / "network.json").write_text(
                json.dumps(captured, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            (dir_ / "hints.json").write_text(
                json.dumps(data.get("hints", []), ensure_ascii=False, indent=2), encoding="utf-8"
            )
            (dir_ / "tables.json").write_text(
                json.dumps(data.get("tables", []), ensure_ascii=False, indent=2), encoding="utf-8"
            )
            (dir_ / "controls.json").write_text(
                json.dumps(data.get("controls", []), ensure_ascii=False, indent=2), encoding="utf-8"
            )
            (dir_ / "charts.json").write_text(
                json.dumps(data.get("charts", []), ensure_ascii=False, indent=2), encoding="utf-8"
            )
            (dir_ / "content.html").write_text(data.get("html", ""), encoding="utf-8")
            (dir_ / "text.txt").write_text(data.get("text", ""), encoding="utf-8")
            try:
                page.screenshot(path=str(dir_ / "screenshot.png"), full_page=True)
            except Exception:
                pass
            meta = {
                "index": i, "tab": name, "dir": safe,
                "url": data.get("url"), "title": data.get("title"),
                "pageHeight": data.get("pageHeight"),
                "hintCount": data.get("hintCount", 0),
                "tableCount": len(data.get("tables", [])),
                "chartCount": len(data.get("charts", [])),
                "controlCount": len(data.get("controls", [])),
                "headings": [h["text"] for h in data.get("headings", [])][:10],
                "cardTitles": data.get("cardTitles", [])[:10],
                "networkCount": len(captured),
            }
            (dir_ / "meta.json").write_text(
                json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(f"  net={meta['networkCount']} hints={meta['hintCount']} "
                  f"tables={meta['tableCount']} charts={meta['chartCount']} "
                  f"controls={meta['controlCount']}")

        browser.close()


if __name__ == "__main__":
    t0 = time.time()
    main()
    print(f"done in {time.time()-t0:.1f}s")
