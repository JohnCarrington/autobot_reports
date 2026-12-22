"""1-minute candles from broker ticks: bid and offer OHLC, keyed by minute start (UTC seconds)."""
import numpy as np
def minute_bars(s, b, a):
    s = np.asarray(s, float); b = np.asarray(b, float); a = np.asarray(a, float)
    k = (s // 60).astype(np.int64); i = np.flatnonzero(np.r_[True, np.diff(k) != 0]); e = np.r_[i[1:], len(k)] - 1
    f = lambda x: (x[i], np.maximum.reduceat(x, i), np.minimum.reduceat(x, i), x[e])
    bo, bh, bl, bc = f(b); ao, ah, al, ac = f(a)
    return dict(t=k[i] * 60, bo=bo, bh=bh, bl=bl, bc=bc, ao=ao, ah=ah, al=al, ac=ac)
