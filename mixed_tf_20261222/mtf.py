"""Mixed-timeframe mechanism (PREREG.md). Candles: dicts of arrays t (start), bo,bh,bl,bc, ao,ah,al,ac."""
import sys
sys.path.insert(0, '/home/autobot/research/chart_indicators_20261222')
import numpy as np
from ind import all_ind
TF = {"1m": 60, "5m": 300, "1h": 3600}
FAM = {"M1all": ("1m", "1m"), "M5all": ("5m", "5m"), "H1all": ("1h", "1h"), "M1+M5": ("1m", "5m"), "M1+H1": ("1m", "1h")}
def configs():
    return [dict(name=f"{f} {c}/{x}", fam=f, ctx=c, exit=x) for f in FAM for c in ("C1", "C2", "C3") for x in ("X100", "X200")]
def agg(m1, sec):
    k = m1["t"] // sec; i = np.flatnonzero(np.r_[True, np.diff(k) != 0]); e = np.r_[i[1:], len(k)] - 1
    out = dict(t=k[i] * sec)
    for s in ("b", "a"):
        out[s + "o"] = m1[s + "o"][i]; out[s + "h"] = np.maximum.reduceat(m1[s + "h"], i)
        out[s + "l"] = np.minimum.reduceat(m1[s + "l"], i); out[s + "c"] = m1[s + "c"][e]
    return out
def prepare(m1, m5=None, h1=None):
    C = {"1m": m1, "5m": m5 if m5 is not None else agg(m1, 300), "1h": h1 if h1 is not None else agg(m1, 3600)}
    I = {k: all_ind(v["bc"]) for k, v in C.items()}
    T = m1["t"] + 60                                    # decision times: each 1m candle's end
    idx = {k: np.searchsorted(C[k]["t"] + TF[k], T, side="right") - 1 for k in C}   # latest finished candle
    ready = np.ones(len(T), bool)
    for k in C:
        j = idx[k]; ok = j >= 0
        jj = np.where(ok, j, 0)
        ready &= ok & ~np.isnan(I[k]["e200"][jj]) & ~np.isnan(I[k]["hist"][jj]) & (jj >= 1)
    return C, I, idx, ready
def run(P, cfg, flat_after=()):
    C, I, idx, ready = P; m1 = C["1m"]; E, H = FAM[cfg["fam"]]; n = len(m1["t"])
    ce, ie, ch, ih = C[E]["bc"], I[E], C[H]["bc"], I[H]
    flat_after = set(flat_after); pos = 0; tr = None; out = []
    def ctx(j, d):
        k = cfg["ctx"]
        if k == "C1": return (ch[j] > ih["e100"][j] and ch[j] > ih["e200"][j]) if d > 0 else (ch[j] < ih["e100"][j] and ch[j] < ih["e200"][j])
        if k == "C2": return (ih["e100"][j] > ih["e100"][j - 1]) if d > 0 else (ih["e100"][j] < ih["e100"][j - 1])
        return (ih["e100"][j] > ih["e200"][j]) if d > 0 else (ih["e100"][j] < ih["e200"][j])
    def close(i, j, why, at_close=False):
        nonlocal pos, tr
        if at_close: tr.update(t1=m1["t"][i] + 60, p1=m1["bc"][i] if pos > 0 else m1["ac"][i])
        else: tr.update(t1=m1["t"][j], p1=m1["bo"][j] if pos > 0 else m1["ao"][j])
        tr["why1"] = why; tr["pips"] = round((tr["p1"] - tr["p0"]) * tr["side"], 1); out.append(tr); pos = 0; tr = None
    for i in range(1, n - 1):
        if pos:
            tr["mae"] = min(tr["mae"], (m1["bl"][i] - tr["p0"]) if pos > 0 else (tr["p0"] - m1["ah"][i]))
        if not ready[i]:
            if pos and i in flat_after: close(i, i + 1, "data gap", True)
            continue
        jh, je = idx[H][i], idx[E][i]; newh = jh != idx[H][i - 1]; newe = je != idx[E][i - 1]
        if pos and newh:
            ref = ih["e100" if cfg["exit"] == "X100" else "e200"][jh]
            if (ch[jh] < ref) if pos > 0 else (ch[jh] > ref):
                close(i, i + 1, f"{H} close beyond the {H} {cfg['exit'][1:]} EMA")
        if pos and i in flat_after: close(i, i + 1, "data gap", True); continue
        if not pos and newe and i not in flat_after:
            for d in (1, -1):
                fast = (ie["e7"][je] > ie["e13"][je] > ie["e21"][je] and ce[je] > ie["e7"][je]) if d > 0 else \
                       (ie["e7"][je] < ie["e13"][je] < ie["e21"][je] and ce[je] < ie["e7"][je])
                mom = ie["hist"][je] > 0 if d > 0 else ie["hist"][je] < 0
                if fast and mom and ctx(jh, d):
                    pos = d; tr = dict(side=d, t0=m1["t"][i + 1], p0=m1["ao"][i + 1] if d > 0 else m1["bo"][i + 1], mae=0.0); break
    if pos: close(n - 1, n - 1, "end of data", True)
    return out
def legs_of(s, b, a):
    sys.path.insert(0, '/home/autobot/research/dominant_moves_20261222')
    from benchmark import zigzag
    s = np.asarray(s); k = np.flatnonzero(np.r_[True, np.diff(np.floor(s)) != 0])
    p = zigzag(list(zip(s[k].tolist(), np.asarray(b)[k].tolist(), np.asarray(a)[k].tolist())))
    return [(x[0], x[1], y[0], y[1]) for x, y in zip(p, p[1:]) if abs(y[1] - x[1]) >= 30 and y[0] - x[0] >= 1800]
def measure(trades, legs, mids):
    """entry delays, premature exits, unnecessary trades. mids(t0,t1) -> (max, min) mid between times."""
    import bisect
    delays = []; prem = 0; unnec = 0; starts = [l[0] for l in legs]
    def leg_at(x):
        k = bisect.bisect_right(starts, x) - 1
        return legs[k] if k >= 0 and legs[k][0] <= x < legs[k][2] else None
    for t in trades:
        L = leg_at(t["t0"])
        if L is None or (1 if L[3] > L[1] else -1) != t["side"]: unnec += 1; continue
        d = 1 if L[3] > L[1] else -1
        if t["t1"] < L[2]:
            hi, lo = mids(t["t1"], L[2]); beyond = (hi - t["p1"]) if d > 0 else (t["p1"] - lo)
            if beyond >= 20: prem += 1
    first = {}
    for t in trades:
        L = leg_at(t["t0"])
        if L is not None and (1 if L[3] > L[1] else -1) == t["side"] and L not in first: first[L] = t
    for L, t in first.items(): delays.append((1 if L[3] > L[1] else -1) * (t["p0"] - L[1]))
    return dict(legs=len(legs), legs_entered=len(delays), entry_delay_median=float(np.median(delays)) if delays else None,
                premature_exits=prem, unnecessary=unnec)

def daily_mtm(trades, m1, start_t=None):
    """Mark-to-market per UTC day: equity (closed + open at the exit-side price of each 1m close) at each day's last
    1m candle, differenced. Trades are marked only from start_t onwards (an open position is marked from start_t)."""
    import datetime as dt
    U = dt.timezone.utc
    t_end = m1["t"] + 60
    day = np.array([dt.datetime.fromtimestamp(x, U).date().isoformat() for x in m1["t"]])
    last = {}                                            # day -> index of its last 1m candle
    for i, d in enumerate(day): last[d] = i
    eq = {d: 0.0 for d in last}
    for t in trades:
        for d, i in last.items():
            te = t_end[i]
            if start_t is not None and te < start_t: continue
            if te < t["t0"]: continue
            if te >= t["t1"]: v = t["pips"]
            else: v = ((m1["bc"][i] - t["p0"]) if t["side"] > 0 else (t["p0"] - m1["ac"][i]))
            base = 0.0
            if start_t is not None and t["t0"] < start_t:      # marked from start_t: subtract the mark at start_t
                j = np.searchsorted(t_end, start_t, 'right') - 1
                base = (m1["bc"][j] - t["p0"]) if t["side"] > 0 else (t["p0"] - m1["ac"][j])
            eq[d] += v - base
    ds = sorted(eq); out = {}; prev = 0.0
    for d in ds:
        if start_t is not None and t_end[last[d]] < start_t: continue
        out[d] = eq[d] - prev; prev = eq[d]
    return out
