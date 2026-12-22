import json, sys
import numpy as np
d = json.load(open(sys.argv[1])); days = d["days"]
print("| Config | Days traded | Trades/day | Net pips (marked daily) | Net/day | Losing days | Max drawdown (daily) | Best day | Entry delay (median of segment medians) | Legs entered | Premature exits | Unnecessary trades |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
for k, x in d["res"].items():
    v = [x["mtm"].get(day, 0.0) for day in days]; act = [y for y in v if y != 0]
    eq = np.cumsum(v); dd = float(np.max(np.maximum.accumulate(np.r_[0, eq]) - np.r_[0, eq]))
    ms = x["meas"]; dl = [m["entry_delay_median"] for m in ms if m["entry_delay_median"] is not None]
    print(f"| {k} | {len(act)} | {x['n']/len(days):.1f} | {sum(v):+.1f} | {sum(v)/len(days):+.2f} | {sum(1 for y in v if y < 0)} | {dd:.1f} | {max(v):+.1f} | "
          f"{np.median(dl) if dl else float('nan'):.1f} | {sum(m['legs_entered'] for m in ms)}/{sum(m['legs'] for m in ms)} | {sum(m['premature_exits'] for m in ms)} | {sum(m['unnecessary'] for m in ms)} |")
print(f"\n{len(days)} days")
