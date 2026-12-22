"""All configurations on archived broker ticks of one year. Indicators continuous across Saturday/Sunday gaps;
positions flattened at the last tick before a missing day (the old segment boundaries of 5578b2a)."""
import sys, json, datetime as dt
sys.path.insert(0, '/home/autobot/research/dominant_moves_20261222'); sys.path.insert(0, '/home/autobot/research/chart_indicators_20261222')
import numpy as np
import run_archive as R
from bars import minute_bars
from mtf import configs, prepare, run, legs_of, measure, daily_mtm
year, outp = sys.argv[1], sys.argv[2]
names = sys.argv[3].split("|") if len(sys.argv) > 3 else None
cf = [c for c in configs() if names is None or c["name"] in names]
# indicator segments (bridge Sat/Sun only) and the position-flatten boundaries (any other gap, incl. a missing Sunday)
segs = []; seg = []; prev = None; ends = set()
for r in R.days:
    d = dt.date.fromisoformat(r["date"])
    if prev:
        gap = [prev + dt.timedelta(days=i) for i in range(1, (d - prev).days)]
        if any(g.weekday() not in (5, 6) for g in gap): segs.append(seg); seg = []
        elif any(g.weekday() != 5 for g in gap): ends.add(prev.isoformat())   # a missing Sunday: flatten
    seg.append(r); prev = d
segs.append(seg)
res = {c["name"]: dict(mtm={}, n=0, meas=[]) for c in cf}; days = []
for seg in segs:
    seg = [r for r in seg if r["date"][:4] == year]
    if len(seg) < 2: continue
    days += [r["date"] for r in seg]
    S, B, A = [], [], []
    for r in seg:
        s, b, a = R.ticks(r); S.append(s); B.append(b); A.append(a)
    S, B, A = np.concatenate(S), np.concatenate(B), np.concatenate(A); o = np.argsort(S, kind="stable"); S, B, A = S[o], B[o], A[o]
    m1 = minute_bars(S, B, A); P = prepare(m1)
    # flatten indices: last 1m candle whose UTC date is a boundary date, when the next candle is a later date
    day = np.array([dt.datetime.fromtimestamp(x, dt.timezone.utc).date().isoformat() for x in m1["t"]])
    fl = [i for i in range(len(day) - 1) if day[i] in ends and day[i + 1] != day[i] and m1["t"][i + 1] - m1["t"][i] > 6 * 3600]
    legs = legs_of(S, B, A); M = (B + A) / 2
    def mids(t0, t1):
        i, j = np.searchsorted(S, t0), np.searchsorted(S, t1, 'right'); return (M[i:j].max(), M[i:j].min()) if j > i else (0, 0)
    for c in cf:
        tr = run(P, c, fl); x = res[c["name"]]; x["n"] += len(tr)
        for k, v in daily_mtm(tr, m1).items(): x["mtm"][k] = x["mtm"].get(k, 0) + v
        x["meas"].append(measure(tr, legs, mids)); x.setdefault("trades", []).extend(tr)
json.dump(dict(days=days, res=res), open(outp, "w"), default=float)
print(year, len(days), "days")
