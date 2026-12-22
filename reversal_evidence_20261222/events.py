"""Matched-depth events (see PREREG.md). Causal features at each event; hindsight label added afterwards."""
import bisect, datetime as dt, statistics as st
REV, DS = 20.0, (10.0, 15.0)
def utcdate(t): return dt.datetime.fromtimestamp(t, dt.timezone.utc).date()
def day_table(s, m):
    """per UTC date: (high, low, close) of mid ticks in this segment"""
    out = {}
    for t, x in zip(s, m):
        d = utcdate(t); o = out.get(d)
        if o is None: out[d] = [x, x, x]
        else:
            if x > o[0]: o[0] = x
            if x < o[1]: o[1] = x
            o[2] = x
    return out
def levels(prev):
    H, L, C = prev; P = (H + L + C) / 3
    return [P, 2 * P - L, 2 * P - H, P + (H - L), P - (H - L)]
def run(s, b, a):
    m = [(x + y) / 2 for x, y in zip(b, a)]
    days = day_table(s, m); dl = sorted(days)
    ev = []; legs = []                # legs: (dir, tO, pO, tE, pE)
    i0 = 0; d = 0; hi = lo = (s[0], m[0], 0)
    O = None; E = None; fired = set(); pending = []
    cur_day = None; dhi = dlo = None; spreads = []
    def feat(i, D, dirn):
        t = s[i]; tE, pE, iE = E; tO, pO, iO = O
        leg = abs(pE - pO); dur = max(tE - tO, 1.0); dte = max(t - tE, 1.0)
        j30 = bisect.bisect_left(s, tE - 1800, 0, iE + 1); n_leg30 = iE - j30 + 1; span30 = min(1800.0, tE - s[j30]) or 1.0
        j15 = bisect.bisect_left(s, tE - 900, 0, iE + 1); p15 = m[max(j15, iO)]
        rec = dirn * (pE - p15); recspan = max(tE - max(s[j15], tO), 1.0)
        dd = utcdate(t); k = dl.index(dd); prev = days.get(dd - dt.timedelta(days=1)) if k > 0 else None
        if k > 0 and prev is None:   # weekend / gap: previous available date if it is the previous trading day
            pd = dl[k - 1]; prev = days[pd] if (dd - pd).days <= 3 else None
        if prev:
            over = (pE - prev[0]) if dirn > 0 else (prev[1] - pE)
            inside = (m[i] < prev[0]) if dirn > 0 else (m[i] > prev[1])
            pdist = min(abs(pE - x) for x in levels(prev))
        else: over = inside = pdist = None
        rng = [days[x][0] - days[x][1] for x in dl[max(0, k - 10):k]]
        adr = st.mean(rng) if len(rng) >= 5 else None
        sp = spreads[-2000:]
        return dict(t=t, D=D, dir=dirn, pE=pE, tE=tE, price=m[i], leg=leg, leg_min=dur / 60, sec_to_event=dte,
                    speed_ratio=(D / dte) / (leg / dur) if leg else None,
                    tickrate_ratio=((i - iE) / dte) / (n_leg30 / span30),
                    approach_ratio=(rec / recspan) / (leg / dur) if leg else None,
                    spread_ratio=(a[i] - b[i]) / (st.median(sp) or 1) if sp else None,
                    pdhl_over=over, back_inside=inside, pivot_dist=pdist,
                    hour=dt.datetime.fromtimestamp(t, dt.timezone.utc).hour,
                    dayrange_ratio=((dhi - dlo) / adr) if adr else None)
    for i, (t, x) in enumerate(zip(s, m)):
        spreads.append(a[i] - b[i])
        dd = utcdate(t)
        if dd != cur_day: cur_day, dhi, dlo = dd, x, x
        else: dhi, dlo = max(dhi, x), min(dlo, x)
        if d == 0:     # initial: find the first 20-pip move
            if x > hi[1]: hi = (t, x, i)
            if x < lo[1]: lo = (t, x, i)
            if hi[1] - lo[1] >= REV:
                if hi[0] > lo[0]: d, O, E = 1, lo, hi
                else: d, O, E = -1, hi, lo
            continue
        tE, pE, iE = E
        if d * (x - pE) > 0:           # new extreme: pullback events resolve as PULLBACK
            for e in pending: e["label"] = "PULLBACK"
            pending = []; E = (t, x, i); fired = set(); continue
        back = d * (pE - x)
        for D in DS:
            if back >= D and D not in fired:
                fired.add(D); e = feat(i, D, d); e["label"] = None; ev.append(e); pending.append(e)
        if back >= REV:                 # turn confirmed
            legs.append((d, O, E)); turn_events = pending; pending = []
            for e in turn_events: e["label"] = "TURN"; e["_legidx"] = len(legs)   # the NEXT leg decides
            d, O, E = -d, E, (t, x, i); fired = set()
    legs.append((d, O, E))
    # resolve TURN -> REVERSAL / OTHER by the following leg (index _legidx)
    for e in ev:
        if e["label"] == "TURN":
            k = e.pop("_legidx")
            if k < len(legs):
                dd_, O_, E_ = legs[k]; sus = abs(E_[1] - O_[1]) >= 30 and E_[0] - O_[0] >= 1800
                fin = k < len(legs) - 1
                e["label"] = "REVERSAL" if sus else ("OTHER" if fin else "UNRESOLVED")
                e["next_leg"] = abs(E_[1] - O_[1])
        elif e["label"] is None: e["label"] = "UNRESOLVED"
    return ev, legs
