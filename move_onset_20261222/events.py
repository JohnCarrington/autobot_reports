"""Events, features and outcomes per PREREG.md.  python events.py <year> <out.json>"""
import sys, json, datetime as dt
sys.path.insert(0, '/home/autobot/research/dominant_moves_20261222')
import numpy as np
import run_archive as R
XS = (5, 10, 15); TGT = 30.0
def per_second(S, M):
    sec = np.floor(S).astype(np.int64); us, i0 = np.unique(sec, return_index=True); i1 = np.r_[i0[1:], len(S)]
    return us, i0, i1, np.maximum.reduceat(M, i0), np.minimum.reduceat(M, i0), M[i1 - 1]
def fractals(S, M):
    mn = (np.floor(S) // 60).astype(np.int64); um, j0 = np.unique(mn, return_index=True)
    h = np.maximum.reduceat(M, j0); l = np.minimum.reduceat(M, j0); j1 = np.r_[j0[1:], len(S)]; c = M[j1 - 1]
    H, L = [], []
    for m in range(2, len(um) - 2):
        if h[m] > max(h[m - 2], h[m - 1], h[m + 1], h[m + 2]): H.append(((um[m + 2] + 1) * 60, h[m]))
        if l[m] < min(l[m - 2], l[m - 1], l[m + 1], l[m + 2]): L.append(((um[m + 2] + 1) * 60, l[m]))
    return um, h, l, c, np.array(H).reshape(-1, 2), np.array(L).reshape(-1, 2)
def dc(hi, lo, X):
    """directional-change events: list of (k_event, k_origin, origin, d, prior)"""
    hi = hi.tolist(); lo = lo.tolist(); out = []
    ph = 0; H = hi[0]; kH = 0; L = lo[0]; kL = 0; lastH = None; lastL = None
    for k in range(1, len(hi)):
        if ph <= 0:
            if lo[k] < L: L = lo[k]; kL = k
            elif hi[k] >= L + X:
                out.append((k, kL, L, 1, (lastH - L) if lastH is not None else np.nan)); lastL = L; ph = 1; H = hi[k]; kH = k; continue
        if ph >= 0:
            if hi[k] > H: H = hi[k]; kH = k
            elif lo[k] <= H - X:
                out.append((k, kH, H, -1, (H - lastL) if lastL is not None else np.nan)); lastH = H; ph = -1; L = lo[k]; kL = k
    return out
def first_hit(M, e, cond_up, cond_dn, d, ext):
    n = len(M); j = e; step = 20000
    while j < n:
        seg = M[j:j + step]
        hit = (seg >= ext + TGT) | (seg < ext) if d > 0 else (seg <= ext - TGT) | (seg > ext)
        if hit.any(): return j + int(np.argmax(hit))
        j += step
    return None
def run_segment(S, B, A):
    M = (B + A) / 2; us, i0, i1, hi, lo, cl = per_second(S, M)
    um, mh, ml, mc, FH, FL = fractals(S, M); out = []
    for X in XS:
        for k, kL, ext, d, prior in dc(hi, lo, X):
            e = i1[k]
            if e >= len(S): continue
            tL = us[kL]; te = us[k] + 1
            y = d * cl[kL:k + 1]; path = np.abs(np.diff(y)).sum()
            dm = np.diff(M[i0[kL]:e]); up = int((d * dm > 0).sum()); dn = int((d * dm < 0).sum())
            w0 = np.searchsorted(us, tL - 1800); near = (lo[w0:kL] <= ext + 2) if d > 0 else (hi[w0:kL] >= ext - 2)
            retest = int(near[0]) + int(((~near[:-1]) & near[1:]).sum()) if len(near) else 0
            F = FH if d > 0 else FL; q = np.searchsorted(F[:, 0], tL, 'right') - 1 if len(F) else -1
            brk = d * (cl[k] - F[q, 1]) if q >= 0 else np.nan
            mi = np.searchsorted(um, tL // 60); rng = mh[mi] - ml[mi]
            rej = 0.5 if rng <= 0 else ((mc[mi] - ml[mi]) / rng if d > 0 else (mh[mi] - mc[mi]) / rng)
            pre = np.searchsorted(S, tL - 1800); pre_rate = (i0[kL] - pre) / 1800.0
            secs = float(te - tL); rate = ((e - i0[kL]) / max(secs, 1.0)) / pre_rate if pre_rate > 0 else np.nan
            x = first_hit(M, e, None, None, d, ext)
            if x is None: x = len(S) - 1; lab = "U"
            else: lab = "S" if (M[x] >= ext + TGT if d > 0 else M[x] <= ext - TGT) else "F"
            pnl = (B[x] - A[e]) if d > 0 else (B[e] - A[x])
            out.append(dict(X=X, d=d, t=float(S[e]), date=dt.datetime.fromtimestamp(S[e], dt.timezone.utc).date().isoformat(),
                            hour=dt.datetime.fromtimestamp(S[e], dt.timezone.utc).hour, lab=lab, pnl=round(float(pnl), 2),
                            bench=float(d * (M[e] - ext) / TGT), tx=float(S[x] - S[e]),
                            eff=float(d * (cl[k] - ext) / path) if path > 0 else 1.0, imb=(up - dn) / max(up + dn, 1),
                            dd=float((np.maximum.accumulate(y) - y).max()), retest=retest, brk=float(brk), rej=float(rej),
                            secs=secs, rate=float(rate), prior=float(prior), spread=float(A[e] - B[e])))
    return out
if __name__ == "__main__":
    year, outp = sys.argv[1], sys.argv[2]; ev = []; nd = 0
    for seg in R.segments():
        seg = [r for r in seg if r["date"][:4] == year]
        if not seg: continue
        nd += len(seg); S, B, A = [], [], []
        for r in seg:
            s, b, a = R.ticks(r); S.append(s); B.append(b); A.append(a)
        S, B, A = np.concatenate(S), np.concatenate(B), np.concatenate(A); o = np.argsort(S, kind="stable")
        ev += run_segment(S[o], B[o], A[o])
    json.dump(dict(days=nd, events=ev), open(outp, "w"))
    print(year, nd, "days", len(ev), "events")
