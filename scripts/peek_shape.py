"""Quickly inspect cronjob dataset response shape (for debugging renderers)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from app.client import UanalyzeClient


def peek(model: str, stock_id: str | None = None) -> None:
    c = UanalyzeClient()
    d = c.get_dataset(model, stock_id)
    print(f"=== {model}" + (f"/{stock_id}" if stock_id else "") + " ===")
    print("top keys:", list(d.keys()))
    dd = d.get("data", {})
    print("data type:", type(dd).__name__)
    if isinstance(dd, dict):
        print("data keys:", list(dd.keys()))
        body = dd.get("data")
        print("body type:", type(body).__name__ if body is not None else "None")
        if isinstance(body, dict):
            firstk = next(iter(body)) if body else None
            print("  first col key:", firstk)
            if firstk and isinstance(body[firstk], dict):
                print("  col entry keys:", list(body[firstk].keys()))
                print("  sample:", json.dumps(body[firstk], ensure_ascii=False)[:400])
        elif isinstance(body, list) and body:
            print("  row0 keys:", list(body[0].keys()))
            print("  row0:", json.dumps(body[0], ensure_ascii=False)[:500])
        # metadata hints
        for mk in ["column_title", "display", "meta", "schema", "columns", "Note"]:
            if mk in dd:
                print(f"  has {mk}:", json.dumps(dd[mk], ensure_ascii=False)[:250])
    elif isinstance(dd, list):
        print("data is list, len=", len(dd))
        if dd:
            print("  row0:", json.dumps(dd[0], ensure_ascii=False)[:400])


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print("usage: peek_shape.py <model> [stock_id]")
        sys.exit(1)
    peek(args[0], args[1] if len(args) > 1 else None)
