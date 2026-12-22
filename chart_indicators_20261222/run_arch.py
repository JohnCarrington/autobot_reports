"""All 21 configurations on the archived broker ticks of one year (same day set and manifest as 5578b2a)."""
import sys, json
sys.path.insert(0, '/home/autobot/research/dominant_moves_20261222')
import numpy as np
from run_archive import segments, ticks
from bars import minute_bars
from mech import configs, run, pivots_of
year, names, outp = sys.argv[1], sys.argv[2].split("|") if len(sys.argv) > 3 else None, sys.argv[-1]
cf = [c for c in configs() if names is None or c["name"] in names]
res = {c["name"]: [] for c in cf}; days = []
for seg in segments():
    if not seg[0]["date"].startswith(year): continue
    days += [r["date"] for r in seg]
    S, B, A = [], [], []
    for r in seg:
        s, b, a = ticks(r); S.append(s); B.append(b); A.append(a)
    S, B, A = np.concatenate(S), np.concatenate(B), np.concatenate(A); o = np.argsort(S, kind="stable")
    m = minute_bars(S[o], B[o], A[o])
    if len(m["t"]) < 300: continue
    piv, day = pivots_of(m)
    for c in cf: res[c["name"]] += run(m, c, piv, day)
json.dump(dict(days=days, trades=res), open(outp, "w"), default=float)
for k, v in res.items(): print(f"{year} {k}: {len(v)} trades, net {sum(t['pips'] for t in v):+.1f}")
