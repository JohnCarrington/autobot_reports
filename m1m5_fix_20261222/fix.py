"""M1+M5 C1/X200 with the declared corrections (PREREG.md)."""
import sys
sys.path.insert(0, '/home/autobot/research/mixed_tf_20261222'); sys.path.insert(0, '/home/autobot/research/chart_indicators_20261222')
import numpy as np, datetime as dt
def configs():
    E = {"B": {}, "E1": dict(ctx="e100"), "E2": dict(rev=1), "E3": dict(ctx="none"), "E1+E2": dict(ctx="e100", rev=1), "E3+E2": dict(ctx="none", rev=1)}
    out = [dict(name=k, **v) for k, v in E.items()]
    for x in ("R1", "R2", "X5"): out.append(dict(name=f"B+{x}", xtra=x))
    for e in ("E1+E2", "E3+E2"):
        for x in ("R1", "R2", "X5"): out.append(dict(name=f"{e}+{x}", xtra=x, **E[e]))
    return out
def day_levels(C5):
    """previous UTC day's pivot levels and high/low, per UTC date, from the 5m bid candles"""
    U = dt.timezone.utc; d = np.array([dt.datetime.fromtimestamp(t, U).date() for t in C5["t"]]); ds = sorted(set(d)); lv = {}
    for k in range(1, len(ds)):
        p = ds[k - 1]
        if (ds[k] - p).days > 3: continue
        s = d == p; H, L, Cc = C5["bh"][s].max(), C5["bl"][s].min(), C5["bc"][s][-1]; P = (H + L + Cc) / 3
        lv[ds[k]] = dict(R1=2 * P - L, S1=2 * P - H, R2=P + H - L, S2=P - H + L, PDH=H, PDL=L)
    return lv, d
def run(Pp, cfg, flat_after=()):
    C, I, idx, ready = Pp; m1 = C["1m"]; c5 = C["5m"]; n = len(m1["t"])
    ie, ih = I["1m"], I["5m"]; ce, ch = m1["bc"], c5["bc"]
    lv, d5 = day_levels(c5); flat_after = set(flat_after)
    pos = 0; tr = None; out = []; armed = False
    def ctx(j, d):
        k = cfg.get("ctx", "c1")
        if k == "none": return True
        if k == "e100": return ch[j] > ih["e100"][j] if d > 0 else ch[j] < ih["e100"][j]
        return (ch[j] > ih["e100"][j] and ch[j] > ih["e200"][j]) if d > 0 else (ch[j] < ih["e100"][j] and ch[j] < ih["e200"][j])
    def close(i, j, why, at_close=False):
        nonlocal pos, tr, armed
        if at_close: tr.update(t1=m1["t"][i] + 60, p1=m1["bc"][i] if pos > 0 else m1["ac"][i])
        else: tr.update(t1=m1["t"][j], p1=m1["bo"][j] if pos > 0 else m1["ao"][j])
        tr["why1"] = why; tr["pips"] = round((tr["p1"] - tr["p0"]) * tr["side"], 1); out.append(tr); pos = 0; tr = None; armed = False
    def extra_exit(j):
        nonlocal armed
        x = cfg.get("xtra")
        if not x or j < 2: return None
        if x in ("R1", "R2"):
            L = lv.get(d5[j])
            if not L: return None
            names = ("R1", "S1") if x == "R1" else ("R1", "R2", "S1", "S2", "PDH", "PDL")
            for nm in names:
                v = L[nm]
                if pos > 0 and v > tr["p0"] and max(c5["bh"][j], c5["bh"][j - 1]) > v and ch[j] < v: return f"rejection: M5 close back below {nm} {v:.1f}"
                if pos < 0 and v < tr["p0"] and min(c5["bl"][j], c5["bl"][j - 1]) < v and ch[j] > v: return f"rejection: M5 close back above {nm} {v:.1f}"
            return None
        if x == "X5":
            if not armed: armed = (ih["rsi"][j] > 70 and ch[j] > ih["bbu"][j]) if pos > 0 else (ih["rsi"][j] < 30 and ch[j] < ih["bbl"][j])
            if armed and ((ih["e7"][j] < ih["e13"][j] and ih["hist"][j] < ih["hist"][j - 1]) if pos > 0 else (ih["e7"][j] > ih["e13"][j] and ih["hist"][j] > ih["hist"][j - 1])):
                return "M5 exhaustion: band + RSI3 stretch, then 7<13 EMA and MACD histogram turning"
        return None
    for i in range(1, n - 1):
        if pos: tr["mae"] = min(tr["mae"], (m1["bl"][i] - tr["p0"]) if pos > 0 else (tr["p0"] - m1["ah"][i]))
        if not ready[i]:
            if pos and i in flat_after: close(i, i + 1, "data gap", True)
            continue
        jh = idx["5m"][i]; newh = jh != idx["5m"][i - 1]
        if pos and newh:
            if (ch[jh] < ih["e200"][jh]) if pos > 0 else (ch[jh] > ih["e200"][jh]): close(i, i + 1, "M5 close beyond the M5 200 EMA")
            else:
                w = extra_exit(jh)
                if w: close(i, i + 1, w)
        if pos and i in flat_after: close(i, i + 1, "data gap", True); continue
        if i in flat_after: continue
        for dd in (1, -1):
            if pos == dd or (pos and not cfg.get("rev")): continue
            fast = (ie["e7"][i] > ie["e13"][i] > ie["e21"][i] and ce[i] > ie["e7"][i]) if dd > 0 else (ie["e7"][i] < ie["e13"][i] < ie["e21"][i] and ce[i] < ie["e7"][i])
            mom = ie["hist"][i] > 0 if dd > 0 else ie["hist"][i] < 0
            if fast and mom and ctx(jh, dd):
                if pos: close(i, i + 1, "reversed by a qualifying opposite entry")
                pos = dd; tr = dict(side=dd, t0=m1["t"][i + 1], p0=m1["ao"][i + 1] if dd > 0 else m1["bo"][i + 1], mae=0.0); armed = False; break
    if pos: close(n - 1, n - 1, "end of data", True)
    return out
