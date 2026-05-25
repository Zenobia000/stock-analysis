"""Sample one record from each missing block-type's dataset to inspect shape."""
from __future__ import annotations

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.client import UanalyzeClient  # noqa: E402
from app.layout import load_tabs  # noqa: E402

TARGET_TYPES = {
    "score", "selection", "radarSelection", "chip", "news",
    "eventLabelKLine", "klineThree", "kLine", "comboChart", "filterTable2",
    "industryEventLabel", "stockComparison", "companyInfo", "stockNote",
    "calculator", "table",
}


def short(v, n=400):
    s = json.dumps(v, ensure_ascii=False, default=str)
    return s[:n] + ("..." if len(s) > n else "")


def main():
    client = UanalyzeClient()
    seen = {}
    for tab in load_tabs():
        for b in tab.blocks:
            if b.type in TARGET_TYPES and b.type not in seen and b.model:
                try:
                    if b.model == "stock_note":
                        d = client.get_stock_note()
                    elif b.model.startswith("article/"):
                        d = client.get_article(b.model.split("/", 1)[1])
                    else:
                        d = client.get_dataset(b.model, "1101")
                    seen[b.type] = (b.model, d)
                    print(f"\n=== {b.type} ({b.model}) ===")
                    print("top keys:", list(d.keys()))
                    data = d.get("data", {})
                    if isinstance(data, dict):
                        print("data keys:", list(data.keys()))
                        inner = data.get("data")
                        if isinstance(inner, dict):
                            print("data.data keys:", list(inner.keys())[:10])
                            for k, v in list(inner.items())[:3]:
                                print(f"  [{k}] type={type(v).__name__}")
                                if isinstance(v, dict):
                                    print(f"    sub-keys: {list(v.keys())[:10]}")
                                    for sk, sv in list(v.items())[:3]:
                                        print(f"    [{sk}] = {short(sv, 120)}")
                        elif isinstance(inner, list):
                            print(f"data.data list len={len(inner)} sample[0]={short(inner[0], 200)}")
                        else:
                            print(f"data.data: {short(inner, 200)}")
                except Exception as e:
                    print(f"FAIL {b.type} ({b.model}): {e}")
                    seen[b.type] = (b.model, None)
        if len(seen) == len(TARGET_TYPES):
            break

    print(f"\n\n--- covered {len(seen)}/{len(TARGET_TYPES)} types ---")
    print("missing:", TARGET_TYPES - set(seen))


if __name__ == "__main__":
    main()
