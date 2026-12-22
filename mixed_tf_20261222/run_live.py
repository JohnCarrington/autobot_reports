"""22 Dec and 15-21 Dec. 1m candles from the frozen broker ticks (14-22 Dec). 5m and 1h: production's stored broker
candles before the first tick (warm-up only), tick-built candles from then on."""
import csv, gzip, glob, json, sys, datetime as dt
import numpy as np
sys.path.insert(0, '/home/autobot/research/chart_indicators_20261222')
from bars import minute_bars
from mtf import configs, prepare, run, agg, legs_of, measure, daily_mtm
U = dt.timezone.utc
D = '/home/autobot/research/dominant_moves_20261222/data/ticks/'
days = ['2026-12-14', '2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18', '2026-12-20', '2026-12-21', '2026-12-22']
S, B, A = [], [], []
for d in days:
    for t, b, a in csv.reader(open(D + d + '.csv')): S.append(int(t) / 1000); B.append(float(b)); A.append(float(a))
S, B, A = np.array(S), np.array(B), np.array(A)
m1 = minute_bars(S, B, A); t_first = S[0]
def store(tf, sec):
    rows = []
    for f in sorted(glob.glob(f'/opt/autobot/data/candles/GBPUSD/{tf}/*.csv*')):
        op = gzip.open if f.endswith('.gz') else open
        for r in csv.DictReader(op(f, 'rt')):
            t = dt.datetime.fromisoformat(r['start_utc'].replace('Z', '+00:00')).timestamp()
            if t + sec <= t_first: rows.append((t, *(float(r[k]) for k in ('sell_open', 'sell_high', 'sell_low', 'sell_close', 'buy_open', 'buy_high', 'buy_low', 'buy_close'))))
    rows.sort(); a = np.array(rows)
    old = dict(t=a[:, 0].astype(np.int64), bo=a[:, 1], bh=a[:, 2], bl=a[:, 3], bc=a[:, 4], ao=a[:, 5], ah=a[:, 6], al=a[:, 7], ac=a[:, 8])
    new = agg(m1, sec); new = {k: v[new["t"] >= t_first // sec * sec + (0 if t_first % sec == 0 else sec)] for k, v in new.items()}
    return {k: np.r_[old[k], new[k]] for k in old}
P = prepare(m1, store('5m', 300), store('1h', 3600))
legs = legs_of(S, B, A); M = (B + A) / 2
def mids(t0, t1):
    i, j = np.searchsorted(S, t0), np.searchsorted(S, t1, 'right'); return (M[i:j].max(), M[i:j].min()) if j > i else (0, 0)
out = {}
print("| Config | 22 Dec trades opened | 22 Dec net (marked to market) | 15–21 Dec net (marked, 5 days) | Days positive (of 6) | Entry delay median (pips) | Legs entered | Premature exits | Unnecessary trades | All trades |\n|---|---|---|---|---|---|---|---|---|---|")
for c in configs():
    st = dt.datetime(2026, 12, 15, tzinfo=U).timestamp()
    tr = [t for t in run(P, c) if t["t1"] > st]; out[c["name"]] = tr
    mtm = daily_mtm(tr, P[0]["1m"], st)
    d22 = [t for t in tr if dt.datetime.fromtimestamp(t["t0"], U).date().isoformat() == '2026-12-22']
    rest = sum(v for k, v in mtm.items() if k != '2026-12-22')
    pos = sum(1 for k in ('2026-12-15', '2026-12-16', '2026-12-17', '2026-12-18', '2026-12-21', '2026-12-22') if mtm.get(k, 0) > 0)
    L = [l for l in legs if l[0] >= dt.datetime(2026, 12, 15, tzinfo=U).timestamp()]
    ms = measure(tr, L, mids)
    print(f"| {c['name']} | {len(d22)} | {mtm.get('2026-12-22',0):+.1f} | {rest:+.1f} | {pos} | {'' if ms['entry_delay_median'] is None else round(ms['entry_delay_median'],1)} | {ms['legs_entered']}/{ms['legs']} | {ms['premature_exits']} | {ms['unnecessary']} | {len(tr)} |")
json.dump(out, open('out_live.json', 'w'), default=float)
