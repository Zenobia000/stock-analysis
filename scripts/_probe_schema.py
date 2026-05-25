"""Tiny ad-hoc probe to print schema summaries for cached datasets."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"


def summarize(obj, depth=0, max_depth=4, max_keys=8) -> str:
    pad = "  " * depth
    if depth > max_depth:
        return f"{pad}..."
    if isinstance(obj, dict):
        ks = list(obj.keys())
        head = f"dict[{len(ks)}]: {ks[:max_keys]}"
        lines = [head]
        for k in ks[:max_keys]:
            v = obj[k]
            kind = type(v).__name__
            if isinstance(v, (dict, list)):
                inner = summarize(v, depth + 1, max_depth, max_keys)
                lines.append(f"{pad}  {k} -> {inner}")
            else:
                vs = repr(v)[:60]
                lines.append(f"{pad}  {k} = {kind} {vs}")
        return "\n".join(lines)
    if isinstance(obj, list):
        head = f"list[{len(obj)}]"
        if obj and isinstance(obj[0], (dict, list)):
            return head + " first=" + summarize(obj[0], depth + 1, max_depth, max_keys)
        if obj:
            return head + " first=" + repr(obj[0])[:60]
        return head + " empty"
    return f"{type(obj).__name__} {repr(obj)[:60]}"


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: _probe_schema.py <cache_basename_substring>")
        return 2
    needle = sys.argv[1]
    matches = [p for p in CACHE.iterdir() if needle.lower() in p.name.lower()]
    if not matches:
        print(f"no cache file matches {needle!r}")
        return 1
    for p in matches[:3]:
        print(f"\n===== {p.name} =====")
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"  load failed: {e}")
            continue
        print(summarize(d, max_depth=int(sys.argv[2]) if len(sys.argv) > 2 else 4))
    return 0


if __name__ == "__main__":
    sys.exit(main())
