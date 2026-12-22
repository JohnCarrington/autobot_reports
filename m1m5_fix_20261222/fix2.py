"""Re-entry restriction with shadow accounting, and the price/100 EMA crossover (PREREG_reentry.md)."""
import sys
sys.path.insert(0, '/home/autobot/research/m1m5_fix_20261222')
import numpy as np
from fix import day_levels
def configs():
    return [dict(name=f"B+{x}" + ("+block" if b else ""), xtra=x, block=b) for x in ("R1", "R2", "X5") for b in (0, 1)] + \
           [dict(name="B", xtra=None, block=0)] + [dict(name=f"X100 {tf}", cross=tf) for tf in ("1m", "5m", "1h")]
def run(Pp, cfg, flat_after=()):
    return cross(Pp, cfg, flat_after) if cfg.get("cross") else restrict(Pp, cfg, flat_after)
def _close(m1, tr, i, j, why, at_close):
    s = tr["side"]
    if at_close: tr.update(t1=m1["t"][i] + 60, p1=m1["bc"][i] if s > 0 else m1["ac"][i])
    else: tr.update(t1=m1["t"][j], p1=m1["bo"][j] if s > 0 else m1["ao"][j])
    tr["why1"] = why; tr["pips"] = round((tr["p1"] - tr["p0"]) * s, 1); return tr
def restrict(Pp, cfg, flat_after=()):
    C, I, idx, ready = Pp; m1 = C["1m"]; c5 = C["5m"]; n = len(m1["t"])
    ie, ih = I["1m"], I["5m"]; ce, ch = m1["bc"], c5["bc"]; lv, d5 = day_levels(c5); flat_after = set(flat_after)
    x = cfg.get("xtra"); out = []; shadows = []; pos = None; block = {1: False, -1: False}; shadow_open = {}
    def exit_reason(tr, j):
        s = tr["side"]
        if (ch[j] < ih["e200"][j]) if s > 0 else (ch[j] > ih["e200"][j]): return "M5 close beyond the M5 200 EMA", False
        if not x or j < 2: return None, False
        if x in ("R1", "R2"):
            L = lv.get(d5[j])
            if not L: return None, False
            for nm in (("R1", "S1") if x == "R1" else ("R1", "R2", "S1", "S2", "PDH", "PDL")):
                v = L[nm]
                if s > 0 and v > tr["p0"] and max(c5["bh"][j], c5["bh"][j - 1]) > v and ch[j] < v: return f"rejection: M5 close back below {nm} {v:.1f}", True
                if s < 0 and v < tr["p0"] and min(c5["bl"][j], c5["bl"][j - 1]) < v and ch[j] > v: return f"rejection: M5 close back above {nm} {v:.1f}", True
            return None, False
        if not tr["armed"]: tr["armed"] = bool((ih["rsi"][j] > 70 and ch[j] > ih["bbu"][j]) if s > 0 else (ih["rsi"][j] < 30 and ch[j] < ih["bbl"][j]))
        if tr["armed"] and ((ih["e7"][j] < ih["e13"][j] and ih["hist"][j] < ih["hist"][j - 1]) if s > 0 else (ih["e7"][j] > ih["e13"][j] and ih["hist"][j] > ih["hist"][j - 1])):
            return "M5 exhaustion", True
        return None, False
    def sig(i, d):
        return ((ie["e7"][i] > ie["e13"][i] > ie["e21"][i] and ce[i] > ie["e7"][i]) if d > 0 else (ie["e7"][i] < ie["e13"][i] < ie["e21"][i] and ce[i] < ie["e7"][i])) and \
               (ie["hist"][i] > 0 if d > 0 else ie["hist"][i] < 0)
    def ctx(j, d):
        return (ch[j] > ih["e100"][j] and ch[j] > ih["e200"][j]) if d > 0 else (ch[j] < ih["e100"][j] and ch[j] < ih["e200"][j])
    def new(i, d, **kw): return dict(side=d, t0=m1["t"][i + 1], p0=m1["ao"][i + 1] if d > 0 else m1["bo"][i + 1], mae=0.0, armed=False, **kw)
    last_opp_j = {1: -1, -1: -1}
    for i in range(1, n - 1):
        jh = idx["5m"][i]; newh = jh != idx["5m"][i - 1]
        gap = i in flat_after
        # open trades (real and shadow): exits at each new finished M5 candle
        for tr in [pos] + list(shadow_open.values()):
            if tr is None: continue
            done = None
            if ready[i] and newh:
                why, added = exit_reason(tr, jh)
                if why: done = _close(m1, tr, i, i + 1, why, False); done["added"] = added
            if done is None and gap: done = _close(m1, tr, i, i + 1, "data gap", True); done["added"] = False
            if done is not None:
                if tr is pos:
                    out.append(tr); pos = None
                    if cfg.get("block") and tr["added"]: block[tr["side"]] = True; tr["block_start"] = True
                else:
                    shadows.append(tr); shadow_open = {k: v for k, v in shadow_open.items() if v is not tr}
        if gap: block = {1: False, -1: False}; continue
        if not ready[i]: continue
        if newh:                                             # reset: M5 close beyond the M5 200 EMA against the blocked side
            for d in (1, -1):
                if block[d] and ((ch[jh] < ih["e200"][jh]) if d > 0 else (ch[jh] > ih["e200"][jh])): block[d] = False
        if pos is not None: continue
        blocked_now = [d for d in (1, -1) if block[d]]
        for d in (1, -1):
            if not sig(i, d): continue
            if ctx(jh, d):
                if block[d]:
                    if ("same", d) not in shadow_open: shadow_open[("same", d)] = new(i, d, kind="same")
                    continue
                pos = new(i, d, during_block=bool(blocked_now)); break
            elif blocked_now and -d in blocked_now and ("opp", d) not in shadow_open and last_opp_j[d] != jh:
                last_opp_j[d] = jh; shadow_open[("opp", d)] = new(i, d, kind="opp_refused_by_context")
    for tr in [pos] + list(shadow_open.values()):
        if tr is None: continue
        _close(m1, tr, n - 1, n - 1, "end of data", True); (out if tr is pos else shadows).append(tr)
    for s in shadows: s["shadow"] = True
    out.extend(shadows)
    return out
def cross(Pp, cfg, flat_after=()):
    C, I, idx, ready = Pp; m1 = C["1m"]; tf = cfg["cross"]; c = C[tf]["bc"]; e = I[tf]["e100"]; n = len(m1["t"])
    flat_after = set(flat_after); out = []; pos = None
    for i in range(1, n - 1):
        j = idx[tf][i]; newc = j != idx[tf][i - 1]
        if pos is not None and i in flat_after: out.append(_close(m1, pos, i, i + 1, "data gap", True)); pos = None
        if i in flat_after or not ready[i] or not newc or not np.isfinite(e[j]): continue
        d = 1 if c[j] > e[j] else (-1 if c[j] < e[j] else 0)
        if d == 0 or (pos is not None and pos["side"] == d): continue
        if pos is not None: out.append(_close(m1, pos, i, i + 1, f"{tf} close crossed the {tf} 100 EMA", False))
        pos = dict(side=d, t0=m1["t"][i + 1], p0=m1["ao"][i + 1] if d > 0 else m1["bo"][i + 1], mae=0.0)
    if pos is not None: out.append(_close(m1, pos, n - 1, n - 1, "end of data", True))
    return out
