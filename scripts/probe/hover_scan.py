"""Hover every ua-tooltip-trigger across all tabs and capture portal content.

Strategy:
  1. Take baseline snapshot of body text length
  2. For each ua-tooltip-trigger element:
     - hover it
     - wait briefly for portal to render
     - find the newly appeared portal node by class patterns
     - capture text + position
     - move mouse away to dismiss
  3. Save per-tab + merged tooltips.md
"""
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
OUT = ROOT / ".artifacts" / "tooltips"
OUT.mkdir(parents=True, exist_ok=True)

load_dotenv(ROOT / ".env")
DASH_URL = os.environ["UANALYZE_DASHBOARD_URL"]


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


def click_tab(page, name: str) -> bool:
    loc = page.locator(f"li.ua-tab-item:has-text('{name}')").first
    try:
        loc.scroll_into_view_if_needed(timeout=4000)
    except Exception:
        pass
    try:
        loc.click(timeout=8000)
        return True
    except Exception:
        return False


JS_FIND_PORTAL = r"""
() => {
  // Common portal container classes for tooltips/popovers
  const sels = [
    '.ua-tooltip-content', '.ua-popover', '.ua-tooltip',
    '.tooltip.show', '.bs-tooltip-auto', '.popover.show',
    '[class*="Tooltip__"]', '[class*="popover"]',
    '[role="tooltip"]',
  ];
  for (const s of sels) {
    const els = document.querySelectorAll(s);
    for (const e of els) {
      const r = e.getBoundingClientRect();
      const t = (e.innerText || '').replace(/\s+/g,' ').trim();
      if (t && r.width > 0 && r.height > 0) {
        return { selector: s, text: t.slice(0, 1000) };
      }
    }
  }
  return null;
}
"""


def hover_capture(page, tab_name: str) -> list[dict]:
    """Find ua-tooltip-trigger elements; hover each; capture portal text."""
    triggers = page.locator(".ua-tooltip-trigger").all()
    print(f"  {len(triggers)} ua-tooltip-trigger elements")
    results: list[dict] = []
    for i, t in enumerate(triggers):
        try:
            t.scroll_into_view_if_needed(timeout=2500)
        except Exception:
            continue
        # find the nearest preceding text (title/label) as context
        try:
            ctx = t.evaluate(
                r"""el => {
                  let p = el;
                  for (let i=0; i<5 && p; i++) {
                    const sib = p.previousElementSibling;
                    if (sib) {
                      const txt = (sib.innerText || '').replace(/\s+/g,' ').trim();
                      if (txt) return txt.slice(0, 120);
                    }
                    const parent = p.parentElement;
                    if (parent) {
                      const txt = (parent.innerText || '').replace(/\s+/g,' ').trim();
                      if (txt) return txt.slice(0, 120);
                    }
                    p = p.parentElement;
                  }
                  return '';
                }"""
            )
        except Exception:
            ctx = ""
        try:
            t.hover(timeout=2000, force=True)
        except Exception:
            continue
        page.wait_for_timeout(450)  # wait for tooltip to render
        portal = page.evaluate(JS_FIND_PORTAL)
        # move mouse away (top-left corner) to dismiss tooltip
        try:
            page.mouse.move(0, 0)
            page.wait_for_timeout(120)
        except Exception:
            pass
        if portal:
            results.append({
                "idx": i, "context": ctx, "text": portal["text"],
                "via_selector": portal["selector"],
            })
    return results


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            viewport={"width": 1600, "height": 1000},
            storage_state=str(STATE_FILE),
        )
        page = ctx.new_page()
        page.goto(DASH_URL, wait_until="networkidle", timeout=60_000)
        page.wait_for_timeout(4000)
        dismiss_modals(page)
        page.wait_for_timeout(800)

        try:
            page.wait_for_selector("li.ua-tab-item", timeout=15_000)
        except Exception:
            print("ERROR: no tab strip; aborting")
            return

        tabs = collect_tabs(page)
        print(f"{len(tabs)} tabs")

        all_lines = ["# Per-Block Tooltip / Hint Texts (captured by hover)\n"]
        all_lines.append("Captured from `ua-tooltip-trigger` portals across all tabs.\n")
        total = 0
        for i, name in enumerate(tabs, 1):
            print(f"[{i}/{len(tabs)}] {name}")
            if not click_tab(page, name):
                dismiss_modals(page); click_tab(page, name)
            try:
                page.wait_for_load_state("networkidle", timeout=15_000)
            except Exception:
                pass
            page.wait_for_timeout(1500)
            dismiss_modals(page)
            # scroll to render lazy-loaded blocks so triggers exist
            page.evaluate(
                r"""async () => {
                  await new Promise(r => {
                    let y = 0; const max = document.body.scrollHeight;
                    const iv = setInterval(() => {
                      y += 800; window.scrollTo(0, y);
                      if (y > max + 1000) { clearInterval(iv); r(); }
                    }, 120);
                  });
                }"""
            )
            page.wait_for_timeout(800)
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_timeout(400)

            tips = hover_capture(page, name)
            print(f"  captured {len(tips)} tooltips")
            total += len(tips)

            safe = f"{i:02d}_{slug(name)}"
            (OUT / f"{safe}.json").write_text(
                json.dumps(tips, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            if tips:
                all_lines.append(f"## {i:02d}. {name}\n")
                seen = set()
                for tip in tips:
                    txt = tip["text"]
                    if txt in seen:
                        continue
                    seen.add(txt)
                    ctx = tip.get("context", "").strip()
                    if ctx:
                        all_lines.append(f"- **{ctx}**\n  > {txt}")
                    else:
                        all_lines.append(f"- {txt}")
                all_lines.append("")
        (OUT / "tooltips_all.md").write_text("\n".join(all_lines), encoding="utf-8")
        print(f"\nTOTAL: {total} tooltips across {len(tabs)} tabs")
        print(f"wrote {OUT/'tooltips_all.md'}")
        browser.close()


if __name__ == "__main__":
    t0 = time.time()
    main()
    print(f"done in {time.time()-t0:.1f}s")
