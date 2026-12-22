"""Entry and exit delays on the three 22 Dec movements (hindsight origins/extremes from the benchmark)."""
import csv, json, datetime as dt
import numpy as np
from bars import minute_bars
from ind import all_ind
U = dt.timezone.utc; T = lambda s: dt.datetime(2026, 12, 22, *map(int, s.split(':')), tzinfo=U).timestamp()
MOVES = [("Overnight decline", -1, T("00:00:00"), 12778.2, T("06:50:52"), 12742.5),
         ("Morning rally", 1, T("06:50:52"), 12742.5, T("13:27:07"), 12813.9),
         ("Afternoon decline", -1, T("13:27:07"), 12813.9, T("17:18:47"), 12778.5)]
D = '/home/autobot/research/dominant_moves_20261222/data/ticks/'
S, B, A = [], [], []
for d in ['2026-12-18', '2026-12-20', '2026-12-21', '2026-12-22']:
    for t, b, a in csv.reader(open(D + d + '.csv')): S.append(int(t) / 1000); B.append(float(b)); A.append(float(a))
m = minute_bars(S, B, A); I = all_ind(m["bc"]); t = m["t"] + 60   # known at candle end
o = json.load(open('out_live.json')); f = lambda x: dt.datetime.fromtimestamp(x, U).strftime('%H:%M')
mid = lambda i: (m["bc"][i] + m["ac"][i]) / 2
print("| Movement | Pips | 100/200 cross in its direction (time, pips after origin) | Config | First entry in its direction (time, pips after origin) | That trade's exit (pips back from the extreme) | Net captured in the movement |")
print("|---|---|---|---|---|---|---|")
for name, d, t0, p0, t1, p1 in MOVES:
    sel = np.flatnonzero((t > t0) & (t <= t1)); cr = None
    for i in sel:
        if (I["e100"][i] - I["e200"][i]) * d > 0 and (I["e100"][i - 1] - I["e200"][i - 1]) * d <= 0: cr = i; break
    already = (I["e100"][sel[0]] - I["e200"][sel[0]]) * d > 0
    crs = "already in its direction at the origin" if already and cr is None else (f"{f(t[cr])}, {d*(mid(cr)-p0):.1f}" if cr is not None else "never")
    for k in ("C1/X100", "C3/X100", "C3/X200", "A4 +RSI not stretched"):
        tr = [x for x in o[k] if x["side"] == d and t0 <= x["t0"] < t1]
        inside = [x for x in o[k] if x["t0"] < t1 and x["t1"] > t0]
        net = 0.0
        for x in inside:   # pips of each trade counted while inside the movement window is approximated by whole trades opened in it
            if t0 <= x["t0"] < t1: net += x["pips"]
        if tr:
            x = tr[0]; print(f"| {name} | {abs(p1-p0):.1f} | {crs} | {k} | {f(x['t0'])}, {d*(x['p0']-p0):.1f} | {d*(p1-x['p1']):.1f} ({f(x['t1'])}) | {net:+.1f} on {sum(1 for x in o[k] if t0 <= x['t0'] < t1)} trades |")
        else: print(f"| {name} | {abs(p1-p0):.1f} | {crs} | {k} | none | | {net:+.1f} |")

print("\n| Movement | Closes beyond the 100 EMA against it | Closes beyond the 200 EMA against it | Separate episodes beyond the 100 EMA |\n|---|---|---|---|")
for name, d, t0, p0, t1, p1 in MOVES:
    sel = np.flatnonzero((t > t0 + 1800) & (t <= t1))        # from 30 min after the origin
    a100 = (m["bc"][sel] - I["e100"][sel]) * d < 0; a200 = (m["bc"][sel] - I["e200"][sel]) * d < 0
    ep = int(np.sum(np.diff(np.r_[0, a100.astype(int)]) == 1))
    print(f"| {name} | {a100.sum()} of {len(sel)} | {a200.sum()} of {len(sel)} | {ep} |")
