"""HTTP client for uanalyze APIs (api.uanalyze.com.tw + cronjob.uanalyze.com.tw).

Auth: cookies extracted from Playwright storage_state.json.
Caching: GET responses cached to disk; TTL configurable per-endpoint family.
"""
from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / "storage_state.json"
CACHE_DIR = ROOT / ".cache"
CACHE_DIR.mkdir(exist_ok=True)

load_dotenv(ROOT / ".env")

API_BASE = "https://api.uanalyze.com.tw"
DATA_BASE = "https://cronjob.uanalyze.com.tw"

DEFAULT_HEADERS = {
    "user-agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36"
    ),
    "accept": "application/json, text/plain, */*",
    "accept-encoding": "gzip, deflate, br",  # 4.2.2: 雷達 3.5MB → 拿 gzip 版
    "accept-language": "zh-TW,zh;q=0.9,en;q=0.8",
    "origin": "https://pro.uanalyze.com.tw",
    "referer": "https://pro.uanalyze.com.tw/",
}

# default TTL by endpoint family (seconds)
TTL_LAYOUT = 24 * 3600        # tab layouts change rarely
TTL_DATA = 60 * 30            # cronjob data refresh every ~30 min
TTL_RADAR = 60 * 60           # radar refresh hourly
TTL_USER = 60 * 5             # user-scoped (notes, settings)


def _safe_filename(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._/-]+", "_", s).strip("_").replace("/", "_")


@dataclass
class CacheEntry:
    body: bytes
    fetched_at: float


def _load_cookies() -> dict[str, str]:
    if not STATE_FILE.exists():
        raise FileNotFoundError(
            f"{STATE_FILE} not found — run `poetry run python scripts/login.py` first"
        )
    state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    cookies: dict[str, str] = {}
    for c in state.get("cookies", []):
        # use any cookie for uanalyze.com.tw — httpx will route by domain
        if "uanalyze.com.tw" in c.get("domain", ""):
            cookies[c["name"]] = c["value"]
    return cookies


class UanalyzeClient:
    def __init__(self, cache: bool = True) -> None:
        self.cookies = _load_cookies()
        self.client = httpx.Client(
            headers=DEFAULT_HEADERS, cookies=self.cookies,
            timeout=httpx.Timeout(30.0, connect=10.0),
            http2=False,  # cronjob seems to be h1
            follow_redirects=True,
        )
        self.cache = cache

    def close(self) -> None:
        self.client.close()

    def __enter__(self) -> "UanalyzeClient":
        return self

    def __exit__(self, *exc) -> None:  # type: ignore[no-untyped-def]
        self.close()

    # ---------- generic GET with disk cache ----------
    def _get_cached(self, url: str, ttl: float) -> dict:
        key = _safe_filename(url.replace("https://", ""))
        cache_path = CACHE_DIR / f"{key}.json"
        if self.cache and cache_path.exists():
            age = time.time() - cache_path.stat().st_mtime
            if age < ttl:
                return json.loads(cache_path.read_text(encoding="utf-8"))
        r = self.client.get(url)
        r.raise_for_status()
        body = r.json()
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
        return body

    # ---------- layout ----------
    def get_layout(self, slug_or_id: str) -> dict:
        """Get tab layout (block list). slug_or_id may be numeric id or pathname slug."""
        url = f"{API_BASE}/user/laboratories/tumdpro/affiliates/{slug_or_id}"
        return self._get_cached(url, TTL_LAYOUT)

    # ---------- data ----------
    def get_dataset(self, model: str, stock_id: str | int | None = None) -> dict:
        """Fetch a cronjob dataset: /data_fetch/api/<Model>[/<StockId>]."""
        path = f"/data_fetch/api/{model}"
        if stock_id is not None:
            path += f"/{stock_id}"
        return self._get_cached(f"{DATA_BASE}{path}", TTL_DATA)

    def get_user_dataset(
        self, model: str, user_id: str | int, stock_id: str | int | None = None
    ) -> dict:
        path = f"/data_fetch/api_user/{model}/{user_id}"
        if stock_id is not None:
            path += f"/{stock_id}"
        return self._get_cached(f"{DATA_BASE}{path}", TTL_USER)

    # ---------- misc ----------
    def get_radar_setting(self, name: str) -> dict:
        return self._get_cached(f"{API_BASE}/user/lab_setting/radar/{name}", TTL_RADAR)

    def get_article(self, article_id: str | int) -> dict:
        return self._get_cached(f"{API_BASE}/data/fetch/article/{article_id}", TTL_LAYOUT)

    def get_stock_note(self) -> dict:
        return self._get_cached(f"{API_BASE}/user/lab_setting/radar/stock_note", TTL_USER)


def get_client() -> UanalyzeClient:
    """Module-level factory."""
    return UanalyzeClient(cache=True)
