"""Quick probe of comboChart cache shape."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"

models = ["IncomeStatement", "StatementOfFinancialPosition", "CashFlows", "FinancialRatio"]

for m in models:
    p = CACHE / f"cronjob.uanalyze.com.tw_data_fetch_api_{m}_1101.json"
    if not p.exists():
        print(f"-- {m} : cache missing")
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    data = d["data"]["data"]
    print(f"--- {m} ---")
    print("sections:", list(data.keys()))
    for sk, sv in data.items():
        child = sv.get("Child") if isinstance(sv, dict) else None
        if not isinstance(child, dict):
            print(f"  [{sk}] direct (no Child) keys: {list(sv.keys())[:8]}")
            continue
        # first leaf
        first_ck = next(iter(child))
        first_cv = child[first_ck]
        combo = first_cv.get("Combo") if isinstance(first_cv, dict) else None
        if isinstance(combo, dict) and combo:
            ck0 = next(iter(combo))
            cv0 = combo[ck0]
            pd = cv0.get("PeriodData") or {}
            yd = cv0.get("YearData") or {}
            pd_keys = list(pd.keys())
            yd_keys = list(yd.keys())
            section = sk
            account = first_ck
            ca = first_cv.get("ChineseAccount", "")
            style = cv0.get("Style", "")
            unit = cv0.get("UnitRef", "")
            print(f"  section={section}")
            print(f"    leaf={account} chineseAccount={ca}")
            print(f"    combo_first_key={ck0} style={style} unit={unit}")
            if pd_keys:
                print(f"    period n={len(pd_keys)} sample={pd_keys[:3]} ... {pd_keys[-3:]}")
            if yd_keys:
                print(f"    year n={len(yd_keys)} sample={yd_keys[:3]} ... {yd_keys[-3:]}")
        else:
            print(f"  [{sk}/{first_ck}] no Combo, leaf keys={list(first_cv.keys())[:8]}")
    display = d["data"].get("display") or {}
    print(f"  display keys ({len(display)}): {list(display.keys())[:6]}")
    print()
