"""Login to uanalyze and save storage state for reuse."""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Windows console: force UTF-8 so Chinese / emoji don't crash on print
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

ROOT = Path(__file__).resolve().parents[2]
STATE_FILE = ROOT / ".secrets/storage_state.json"
OUTPUT = ROOT / "output" / "login"
OUTPUT.mkdir(parents=True, exist_ok=True)

load_dotenv(ROOT / ".env")
LOGIN_URL = os.environ["UANALYZE_LOGIN_URL"]
DASH_URL = os.environ["UANALYZE_DASHBOARD_URL"]
EMAIL = os.environ["UANALYZE_EMAIL"]
PASSWORD = os.environ["UANALYZE_PASSWORD"]


def dismiss_modals(page) -> None:
    """Click any 'got-it' / close buttons that often appear after login."""
    for selector in [
        "button.got-it",
        "button:has-text('我知道了')",
        "button.close",
    ]:
        for btn in page.locator(selector).all():
            try:
                if btn.is_visible():
                    btn.click(timeout=1500)
                    page.wait_for_timeout(300)
            except Exception:
                pass


def login(headless: bool = True) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()

        page.goto(LOGIN_URL, wait_until="networkidle", timeout=60_000)
        page.wait_for_selector("input[name=email]", timeout=15_000)
        page.wait_for_timeout(1500)
        dismiss_modals(page)  # close 'new-version' / promo modals that block clicks

        page.fill("input[name=email]", EMAIL)
        page.fill("input[name=password]", PASSWORD)
        page.wait_for_timeout(500)
        dismiss_modals(page)  # re-check; modals can reappear

        # Submit button has 'disabled' class until both fields filled
        submit = page.locator("button[type=submit]:has-text('登入')").first
        submit.click()

        # Wait for navigation away from login-page
        try:
            page.wait_for_url(lambda u: "login-page" not in u, timeout=20_000)
        except PWTimeout:
            page.screenshot(path=str(OUTPUT / "login_fail.png"), full_page=True)
            raise SystemExit(f"login failed; still at {page.url}")

        page.wait_for_load_state("networkidle", timeout=30_000)
        dismiss_modals(page)
        page.screenshot(path=str(OUTPUT / "post_login.png"), full_page=True)

        # Try dashboard to verify auth
        page.goto(DASH_URL, wait_until="networkidle", timeout=60_000)
        page.wait_for_timeout(2000)
        dismiss_modals(page)
        page.screenshot(path=str(OUTPUT / "dashboard.png"), full_page=True)

        print(f"final url: {page.url}")
        print(f"title:     {page.title()}")

        ctx.storage_state(path=str(STATE_FILE))
        print(f"saved storage state -> {STATE_FILE}")
        browser.close()


if __name__ == "__main__":
    headless = "--headed" not in sys.argv
    login(headless=headless)
