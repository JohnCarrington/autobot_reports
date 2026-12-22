"""Replay on broker-tick days (frozen copies). Bars from 14 Dec onwards so the 200 EMA is warm; results per day."""
import sys, csv, json, datetime as dt
import numpy as np
from bars import minute_bars
from mech import configs, run, pivots_of
D = '/home/autobot/research/dominant_moves_20261222/data/ticks/'
days = ['2026-12-14', '2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18', '2026-12-20', '2026-12-21', '2026-12-22']
S, B, A = [], [], []
for d in days:
    for t, b, a in csv.reader(open(D + d + '.csv')): S.append(int(t) / 1000); B.append(float(b)); A.append(float(a))
m = minute_bars(S, B, A); piv, day = pivots_of(m)
U = dt.timezone.utc; out = {}
for cfg in configs():
    tr = run(m, cfg, piv, day); out[cfg["name"]] = tr
json.dump(out, open('out_live.json', 'w'), default=float)
print(f"pivot 22 Dec {piv[dt.date(2026,12,22)]:.1f}")
print("| Config | 22 Dec trades | 22 Dec net | 15 Dec | 16 Dec | 17 Dec | 18 Dec | 21 Dec |\n|---|---|---|---|---|---|---|---|")
for k, tr in out.items():
    by = {}
    for t in tr:
        d = dt.datetime.fromtimestamp(t["t1"], U).date().isoformat(); by.setdefault(d, []).append(t["pips"])
    f = lambda d: f"{sum(by.get(d, [])):+.1f} ({len(by.get(d, []))})"
    print(f"| {k} | {len(by.get('2026-12-22', []))} | {sum(by.get('2026-12-22', [])):+.1f} | {f('2026-12-15')} | {f('2026-12-16')} | {f('2026-12-17')} | {f('2026-12-18')} | {f('2026-12-21')} |")
