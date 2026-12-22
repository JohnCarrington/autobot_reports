"""The pre-declared mechanism (PREREG.md) on 1-minute bid candles. Decide at a candle's close; fill at the first tick
after it (the next candle's opening bid/offer)."""
import numpy as np
from ind import all_ind
CTX = ("C0", "C1", "C2", "C3"); EXITS = ("X100", "X200", "XS", "XE")
def configs():
    out = [dict(name=f"{c}/{x}", ctx=c, exit=x) for c in CTX for x in EXITS]
    base = dict(ctx="C1", exit="X100")
    out += [dict(base, name="A1 no FAST", nofast=1), dict(base, name="A2 no MOM", nomom=1),
            dict(base, name="A3 +pivot", piv=1), dict(base, name="A4 +RSI not stretched", rsi=1),
            dict(base, name="A5 +inside band", band=1)]
    return out
def run(m, cfg, pivots, day_of):
    c = m["bc"]; I = all_ind(c); n = len(c); trades = []; pos = 0; armed = False; tr = None
    e7, e13, e21, e100, e200, h, r, bu, bl = (I[k] for k in ("e7", "e13", "e21", "e100", "e200", "hist", "rsi", "bbu", "bbl"))
    def ctx_ok(i, d):
        k = cfg["ctx"]
        if k == "C0": return True
        if k == "C1": return (c[i] > e100[i] and c[i] > e200[i]) if d > 0 else (c[i] < e100[i] and c[i] < e200[i])
        if k == "C2": return (e100[i] > e100[i - 1]) if d > 0 else (e100[i] < e100[i - 1])
        if k == "C3": return (e100[i] > e200[i]) if d > 0 else (e100[i] < e200[i])
    def entry(i, d):
        fast = (e7[i] > e13[i] > e21[i] and c[i] > e7[i]) if d > 0 else (e7[i] < e13[i] < e21[i] and c[i] < e7[i])
        mom = h[i] > 0 if d > 0 else h[i] < 0
        ok = (fast or cfg.get("nofast")) and (mom or cfg.get("nomom")) and ctx_ok(i, d)
        if ok and cfg.get("piv"):
            p = pivots.get(day_of[i]); ok = p is not None and ((c[i] > p) if d > 0 else (c[i] < p))
        if ok and cfg.get("rsi"): ok = r[i] <= 70 if d > 0 else r[i] >= 30
        if ok and cfg.get("band"): ok = c[i] <= bu[i] if d > 0 else c[i] >= bl[i]
        return ok
    def exit_(i, d):
        x = cfg["exit"]; below100 = c[i] < e100[i] if d > 0 else c[i] > e100[i]
        if x == "X100": return below100, "close beyond the 100 EMA"
        if x == "X200": return (c[i] < e200[i] if d > 0 else c[i] > e200[i]), "close beyond the 200 EMA"
        if x == "XS": return below100 and ((e100[i] < e100[i - 1]) if d > 0 else (e100[i] > e100[i - 1])), "close beyond a turning 100 EMA"
        if x == "XE":
            if below100: return True, "close beyond the 100 EMA (backstop)"
            if armed and ((e7[i] < e13[i] and h[i] < h[i - 1]) if d > 0 else (e7[i] > e13[i] and h[i] > h[i - 1])):
                return True, "exhaustion: RSI3 and band stretch earlier, now 7<13 EMA and MACD histogram falling"
            return False, ""
    for i in range(201, n - 1):
        if np.isnan(e200[i]) or np.isnan(h[i]): continue
        j = i + 1                                         # fill on the next candle's first tick
        if pos:
            tr["mae"] = min(tr["mae"], (m["bl"][i] - tr["p0"]) if pos > 0 else (tr["p0"] - m["ah"][i]))
            if cfg["exit"] == "XE" and not armed:
                armed = (r[i] > 70 and c[i] > bu[i]) if pos > 0 else (r[i] < 30 and c[i] < bl[i])
            done, why = exit_(i, pos)
            if done:
                tr.update(t1=m["t"][j], p1=m["bo"][j] if pos > 0 else m["ao"][j], why1=why); trades.append(tr); pos = 0; armed = False
                continue
        else:
            for d in (1, -1):
                if entry(i, d):
                    pos = d; tr = dict(side=d, t0=m["t"][j], p0=m["ao"][j] if d > 0 else m["bo"][j], mae=0.0); break
    if pos:
        tr.update(t1=m["t"][-1] + 60, p1=m["bc"][-1] if pos > 0 else m["ac"][-1], why1="end of data"); trades.append(tr)
    for t in trades: t["pips"] = round((t["p1"] - t["p0"]) * t["side"], 1)
    return trades
def pivots_of(m):
    import datetime as dt
    U = dt.timezone.utc; day = np.array([dt.datetime.fromtimestamp(t, U).date() for t in m["t"]])
    piv = {}; ds = sorted(set(day))
    for k in range(1, len(ds)):
        prev = ds[k - 1]
        if (ds[k] - prev).days > 3: continue
        sel = day == prev; H, L, C = m["bh"][sel].max(), m["bl"][sel].min(), m["bc"][sel][-1]
        piv[ds[k]] = (H + L + C) / 3
    return piv, day
