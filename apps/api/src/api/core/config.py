"""Centralised paths + env config.

Apps/api root: this file lives at apps/api/src/api/core/config.py.
Project root:  five `.parent` jumps up.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[5]
STATE_FILE = ROOT / "storage_state.json"
CACHE_DIR = ROOT / ".cache"
OUTPUT_DIR = ROOT / "output"
BLOCKS_FILE = OUTPUT_DIR / "analysis" / "blocks_per_tab.json"
LOG_DIR = ROOT / "logs"

CACHE_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

load_dotenv(ROOT / ".env")

DEFAULT_STOCK = os.environ.get("DEFAULT_STOCK_ID", "1101")
API_BASE = "https://api.uanalyze.com.tw"
DATA_BASE = "https://cronjob.uanalyze.com.tw"
