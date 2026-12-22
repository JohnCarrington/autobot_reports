"""Development (2024) analysis: AUC per feature for REVERSAL vs PULLBACK at D; logistic fit frozen to model_2024.json.
   python analyse.py dev     -> 2024 only, writes the frozen directions and model
   python analyse.py val     -> applies the frozen file to 2025, once"""
import json, glob, sys, math
import numpy as np
FEATS = ["leg", "leg_min", "sec_to_event", "speed_ratio", "tickrate_ratio", "approach_ratio", "spread_ratio",
         "pdhl_over", "back_inside", "pivot_dist", "hour", "dayrange_ratio"]
def load(y):
    ev = []
    for f in glob.glob(f"out/ev_{y}_*.json"): ev += json.load(open(f))
    return ev
def auc(pos, neg):
    x = np.r_[pos, neg]; r = x.argsort().argsort() + 1.0
    # average ranks for ties
    _, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    sums = np.bincount(inv, weights=r); r = (sums / cnt)[inv]
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))
def boot(pos, neg, n=300, seed=1):
    g = np.random.default_rng(seed); a = []
    for _ in range(n): a.append(auc(g.choice(pos, len(pos)), g.choice(neg, len(neg))))
    return np.percentile(a, [2.5, 97.5])
def table(ev, D):
    E = [e for e in ev if e["D"] == D and e["label"] in ("REVERSAL", "PULLBACK")]
    lab = np.array([e["label"] == "REVERSAL" for e in E])
    out = {}
    for f in FEATS:
        v = np.array([np.nan if e[f] is None else float(e[f]) for e in E])
        ok = ~np.isnan(v)
        if f == "hour":
            out[f] = None; continue
        out[f] = (auc(v[ok & lab], v[ok & ~lab]), int((ok & lab).sum()), int((ok & ~lab).sum()), v, lab, ok)
    return E, lab, out
def design(E, keep):
    X = []
    for e in E:
        row = []
        for f in keep:
            x = e[f]; x = np.nan if x is None else float(x)
            row.append(x)
        h = e["hour"]; row += [math.sin(2 * math.pi * h / 24), math.cos(2 * math.pi * h / 24)]
        X.append(row)
    X = np.array(X); return X
def fit_logit(X, y, iters=3000, lr=0.1, l2=1e-3):
    w = np.zeros(X.shape[1] + 1); Xb = np.c_[np.ones(len(X)), X]
    for _ in range(iters):
        p = 1 / (1 + np.exp(-Xb @ w)); g = Xb.T @ (p - y) / len(y) + l2 * np.r_[0, w[1:]]; w -= lr * g
    return w
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "dev":
        ev = load(2024); res = {}
        for D in (10.0, 15.0):
            E, lab, out = table(ev, D)
            n = {k: sum(1 for e in ev if e["D"] == D and e["label"] == k) for k in ("REVERSAL", "PULLBACK", "OTHER", "UNRESOLVED")}
            print(f"\n## 2024, D={D:g}: {n}, base rate REVERSAL among R+P {lab.mean():.3f}")
            print("| Feature | AUC | 95% CI | n reversal | n pullback | median reversal | median pullback |\n|---|---|---|---|---|---|---|")
            dirs = {}
            for f, o in out.items():
                if o is None: continue
                a, npos, nneg, v, l, ok = o; ci = boot(v[ok & l], v[ok & ~l])
                print(f"| {f} | {a:.3f} | {ci[0]:.3f}–{ci[1]:.3f} | {npos} | {nneg} | {np.median(v[ok&l]):.2f} | {np.median(v[ok&~l]):.2f} |")
                dirs[f] = 1 if a >= 0.5 else -1
            # hour: reversal share by hour
            hr = {}
            for e in E: hr.setdefault(e["hour"], []).append(e["label"] == "REVERSAL")
            print("\nReversal share by UTC hour: " + ", ".join(f"{h:02d} {100*np.mean(v):.0f}% (n{len(v)})" for h, v in sorted(hr.items())))
            keep = [f for f in FEATS if f not in ("hour",)]
            X = design(E, keep); mu = np.nanmean(X, 0); sd = np.nanstd(X, 0); sd[sd == 0] = 1
            Xz = np.nan_to_num((X - mu) / sd); Xz = np.clip(Xz, -5, 5); y = lab.astype(float)
            w = fit_logit(Xz, y); p = 1 / (1 + np.exp(-np.c_[np.ones(len(Xz)), Xz] @ w))
            print(f"\nLogistic (all features + hour sin/cos), in-sample 2024 AUC {auc(p[y==1], p[y==0]):.3f}")
            res[str(D)] = dict(dirs=dirs, keep=keep, mu=mu.tolist(), sd=sd.tolist(), w=w.tolist(),
                               p_quantiles=np.percentile(p, [50, 75, 90, 95]).tolist())
        json.dump(res, open("model_2024.json", "w"), indent=1)
    else:
        M = json.load(open("model_2024.json")); ev = load(2025)
        for D in (10.0, 15.0):
            m = M[str(D)]; E, lab, out = table(ev, D)
            n = {k: sum(1 for e in ev if e["D"] == D and e["label"] == k) for k in ("REVERSAL", "PULLBACK", "OTHER", "UNRESOLVED")}
            print(f"\n## 2025 (validation, frozen 2024 directions), D={D:g}: {n}, base rate {lab.mean():.3f}")
            print("| Feature | 2024 direction | AUC in that direction | 95% CI | Useful (>= 0.60)? |\n|---|---|---|---|---|")
            for f, o in out.items():
                if o is None: continue
                a, npos, nneg, v, l, ok = o; d = m["dirs"][f]; aa = a if d > 0 else 1 - a
                ci = boot(v[ok & l], v[ok & ~l]); ci = ci if d > 0 else (1 - ci[1], 1 - ci[0])
                print(f"| {f} | {'higher = reversal' if d>0 else 'lower = reversal'} | {aa:.3f} | {ci[0]:.3f}–{ci[1]:.3f} | {'YES' if aa >= 0.60 else 'no'} |")
            X = design(E, m["keep"]); Xz = np.clip(np.nan_to_num((X - np.array(m["mu"])) / np.array(m["sd"])), -5, 5)
            p = 1 / (1 + np.exp(-np.c_[np.ones(len(Xz)), Xz] @ np.array(m["w"]))); y = lab
            a = auc(p[y], p[~y]); print(f"\nFrozen 2024 logistic on 2025: AUC {a:.3f} -> {'USEFUL' if a >= 0.60 else 'not useful'}")
