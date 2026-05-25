"""Quick view of verify_rebuild report.json."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
report = json.loads((ROOT / "output/verify/report.json").read_text(encoding="utf-8"))

print(f"Total tabs: {len(report.get('tabs', []))}")
print()
for t in report.get("tabs", []):
    name = t.get("name", "?")
    s = t.get("summary", {}) or {}
    line = (
        f"  {t.get('index','?'):>2} {name:<28} "
        f"blocks={s.get('block_count','?'):>3} "
        f"warn={s.get('border_warning','?'):>3} "
        f"danger={s.get('border_danger','?'):>3} "
        f"placeholder={s.get('placeholder','?'):>3} "
        f"ok={t.get('ok','?')}"
    )
    print(line)
