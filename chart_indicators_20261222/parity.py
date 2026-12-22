"""Parity: these arrays against AutoBot's own prices/indicators.py on the 22 Dec 1-minute candles."""
import sys, csv, datetime as dt
from decimal import Decimal
sys.path.insert(0, '/opt/autobot')
from prices.indicators import ema, macd, rsi, bollinger
from prices.model import Candle
import numpy as np
from bars import minute_bars
import ind
S, B, A = [], [], []
for d in ('2026-12-21', '2026-12-22'):
    for t, b, a in csv.reader(open(f'/home/autobot/research/dominant_moves_20261222/data/ticks/{d}.csv')):
        S.append(int(t) / 1000); B.append(float(b)); A.append(float(a))
m = minute_bars(S, B, A)
U = dt.timezone.utc
C = [Candle('1m', dt.datetime.fromtimestamp(t, U), dt.datetime.fromtimestamp(t + 60, U), *(Decimal(str(round(m[k][i], 1))) for k in ('ao','ah','al','ac','bo','bh','bl','bc'))) for i, t in enumerate(m['t'])]
c = np.round(m['bc'], 1); I = ind.all_ind(c); worst = {}
def cmp(name, ref, arr):
    diffs = [abs(float(v) - arr[i]) for i, cc in enumerate(C) if (v := ref.get(cc.start)) is not None]
    worst[name] = (len(diffs), max(diffs))
for p in (7, 13, 21, 100, 200): cmp(f'ema{p}', ema(C, 'sell', p), I[f'e{p}'])
M = macd(C, 'sell', 35, 45, 30); cmp('macd_hist', {k: v.histogram for k, v in M.items()}, I['hist'])
cmp('rsi3', rsi(C, 'sell', 3), I['rsi'])
Bd = bollinger(C, 'sell', 20, 2); cmp('bb_upper', {k: v.upper for k, v in Bd.items()}, I['bbu'])
for k, v in worst.items(): print(f"{k}: {v[0]} values compared, largest difference {v[1]:.2e}")
