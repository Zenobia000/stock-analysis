"""Verify the rebuild — open each tab in the local FastAPI app, scroll to bottom,
count rendered blocks, capture screenshot, report failures.

Resumable strategy (changed 2026-05-25):
- Per-tab fresh BrowserContext so a crashed/leaked tab cannot poison the rest.
- Per-tab try/except BaseException so any failure (including Playwright internals)
  is recorded as ok=False and the loop continues.
- Incremental write: each finished tab appends a line to report.partial.jsonl;
  on KeyboardInterrupt we still synthesise report.json from what's on disk.
- Replaced wait_until="networkidle" (which hangs forever on Plotly/htmx polling)
  with "domcontentloaded" + custom poll waiting for .block-placeholder to drain.
- CLI flags:
    --stock 1101          stock id to query
    --only 5,12,20        only run these tab indices (1-based)
    --resume              skip tabs already in report.partial.jsonl
    --base http://...     override app base url
    --tab-timeout 45      wall-clock seconds per tab
"""
from __future__ import annotations

import argparse
import json
import signal
import sys
import time
from pathlib import Path

from playwright.sync_api import Browser, Playwright, sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "verify"
OUT.mkdir(parents=True, exist_ok=True)
BLOCKS_FILE = ROOT / "output" / "analysis" / "blocks_per_tab.json"
PARTIAL = OUT / "report.partial.jsonl"
REPORT = OUT / "report.json"

DEFAULT_BASE = "http://127.0.0.1:8765"
DEFAULT_STOCK = "1101"

_INTERRUPTED = False


def _on_sigint(signum, frame) -> None:  # noqa: ARG001
    global _INTERRUPTED
    if _INTERRUPTED:
        # second Ctrl+C → hard exit, let the process die
        print("\n[verify] second SIGINT received, aborting hard.", file=sys.stderr)
        raise KeyboardInterrupt
    _INTERRUPTED = True
    print("\n[verify] SIGINT received, will stop after current tab. Ctrl+C again to abort.",
          file=sys.stderr)


def _safe_slug(s: str, n: int = 30) -> str:
    return "".join(c for c in s if c.isalnum() or c in "._-")[:n]


def _load_done_indices() -> set[int]:
    if not PARTIAL.exists():
        return set()
    done: set[int] = set()
    for line in PARTIAL.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            done.add(int(json.loads(line)["index"]))
        except Exception:
            continue
    return done


def _append_partial(record: dict) -> None:
    with PARTIAL.open("a", encoding="utf-8") as fp:
        fp.write(json.dumps(record, ensure_ascii=False) + "\n")


def _synthesise_report() -> list[dict]:
    if not PARTIAL.exists():
        return []
    rows: dict[int, dict] = {}
    for line in PARTIAL.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        # last write wins (allows reruns to overwrite a prior FAIL)
        rows[int(r["index"])] = r
    out = [rows[k] for k in sorted(rows)]
    REPORT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def _wait_for_blocks(page, expected: int, tab_timeout_s: float) -> tuple[int, int, int]:
    """Scroll to bottom progressively and wait for .block-placeholder to drain.

    Returns (rendered, remaining_placeholders, error_cards).
    Bails as soon as placeholders hit 0 OR wall-clock budget is exhausted.
    """
    # Initial scroll pass: 600px steps with 250ms gap until past bottom.
    page.evaluate(
        r"""async () => {
            await new Promise(r => {
              let y = 0; const step = 600;
              const iv = setInterval(() => {
                y += step;
                window.scrollTo(0, y);
                if (y > document.body.scrollHeight + 1000) {
                  clearInterval(iv); r();
                }
              }, 250);
            });
        }"""
    )
    deadline = time.monotonic() + tab_timeout_s
    while time.monotonic() < deadline:
        remaining = page.locator(".block-placeholder").count()
        if remaining == 0:
            break
        # nudge: re-scroll bottom in case intersect-once didn't trigger
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(400)
    remaining = page.locator(".block-placeholder").count()
    rendered = page.locator(".block-card:not(.block-placeholder)").count()
    error_cards = page.locator(".card.border-danger, .card.border-warning").count()
    return rendered, remaining, error_cards


def _run_tab(browser: Browser, t: dict, stock: str, base: str,
             tab_timeout_s: float, goto_timeout_ms: int) -> dict:
    slug = t.get("pathname") or t.get("tab_id") or f"tab-{t['index']}"
    url = f"{base}/tab/{slug}?stock_id={stock}"
    expected = t["block_count"]
    record: dict = {
        "index": t["index"], "tab": t["tab"], "slug": slug,
        "stock": stock, "expected": expected, "url": url,
    }
    ctx = None
    page = None
    try:
        ctx = browser.new_context(viewport={"width": 1600, "height": 1000})
        page = ctx.new_page()
        # domcontentloaded is enough; networkidle hangs on plotly/htmx polling
        page.goto(url, wait_until="domcontentloaded", timeout=goto_timeout_ms)
        page.wait_for_timeout(400)
        rendered, remaining, error_cards = _wait_for_blocks(page, expected, tab_timeout_s)
        ok = remaining == 0 and rendered >= expected
        record.update({
            "rendered": rendered,
            "remaining_placeholders": remaining,
            "errors": error_cards,
            "ok": ok,
        })
        try:
            shot = OUT / f"{t['index']:02d}_{_safe_slug(t['tab'])}.png"
            page.screenshot(path=str(shot), full_page=True)
            record["screenshot"] = shot.name
        except BaseException as e:  # noqa: BLE001
            record["screenshot_error"] = repr(e)
    except KeyboardInterrupt:
        record.update({"ok": False, "error": "interrupted"})
        raise
    except BaseException as e:  # noqa: BLE001
        record.update({"ok": False, "error": f"{type(e).__name__}: {e}"})
    finally:
        # always tear down the per-tab context so the next tab gets a clean slate
        if page is not None:
            try:
                page.close()
            except BaseException:
                pass
        if ctx is not None:
            try:
                ctx.close()
            except BaseException:
                pass
    return record


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", default=DEFAULT_STOCK, help="stock id (default: 1101)")
    p.add_argument("--only", default="",
                   help="comma-separated tab indices to run (1-based). empty=all")
    p.add_argument("--resume", action="store_true",
                   help="skip tabs already present in report.partial.jsonl")
    p.add_argument("--base", default=DEFAULT_BASE, help=f"app base url ({DEFAULT_BASE})")
    p.add_argument("--tab-timeout", type=float, default=45.0,
                   help="wall-clock seconds per tab (default 45)")
    p.add_argument("--goto-timeout", type=float, default=20.0,
                   help="page.goto timeout seconds (default 20)")
    p.add_argument("--reset", action="store_true",
                   help="delete report.partial.jsonl before running")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    if args.reset and PARTIAL.exists():
        PARTIAL.unlink()
        print(f"[verify] cleared {PARTIAL.name}")

    tabs_data = json.loads(BLOCKS_FILE.read_text(encoding="utf-8"))

    only: set[int] = set()
    if args.only.strip():
        only = {int(x) for x in args.only.split(",") if x.strip()}

    done = _load_done_indices() if args.resume else set()
    if done:
        print(f"[verify] resume: skipping {len(done)} already-done tabs: "
              f"{sorted(done)}")

    queue = [t for t in tabs_data
             if (not only or t["index"] in only)
             and t["index"] not in done]
    if not queue:
        print("[verify] nothing to do (filters left empty queue)")
        _synthesise_report()
        return 0

    signal.signal(signal.SIGINT, _on_sigint)

    pw: Playwright | None = None
    browser: Browser | None = None
    aborted = False
    try:
        pw = sync_playwright().start()
        browser = pw.chromium.launch(headless=True)
        for t in queue:
            if _INTERRUPTED:
                print("[verify] interrupt flag set, stopping loop")
                aborted = True
                break
            print(f"[{t['index']:02d}] {t['tab']}  expected={t['block_count']}")
            t0 = time.time()
            rec = _run_tab(browser, t, args.stock, args.base,
                           args.tab_timeout, int(args.goto_timeout * 1000))
            rec["elapsed_s"] = round(time.time() - t0, 2)
            _append_partial(rec)
            mark = "OK" if rec.get("ok") else "FAIL"
            extra = (f"rendered={rec.get('rendered')} remain={rec.get('remaining_placeholders')} "
                     f"err={rec.get('errors')}" if "rendered" in rec else
                     f"error={rec.get('error')}")
            print(f"  -> {mark}  {extra}  ({rec['elapsed_s']}s)")
    except KeyboardInterrupt:
        aborted = True
        print("[verify] hard KeyboardInterrupt", file=sys.stderr)
    finally:
        if browser is not None:
            try:
                browser.close()
            except BaseException:
                pass
        if pw is not None:
            try:
                pw.stop()
            except BaseException:
                pass

    results = _synthesise_report()
    ok_n = sum(1 for r in results if r.get("ok"))
    print(f"\n=== SUMMARY: {ok_n}/{len(results)} OK"
          + (" (aborted, partial)" if aborted else "") + " ===")
    for r in results:
        if not r.get("ok"):
            print(f"  FAIL [{r['index']:02d}] {r['tab']}: "
                  f"{r.get('error') or r}")
    return 0 if (not aborted and ok_n == len(results)) else 1


if __name__ == "__main__":
    t0 = time.time()
    rc = main()
    print(f"done in {time.time()-t0:.1f}s")
    sys.exit(rc)
