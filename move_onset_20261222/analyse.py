"""dev:  python analyse.py dev   -> 2024 tables + model_2024.json (frozen)
   val:  python analyse.py val   -> 2025 with the frozen model only"""
import sys, json, hashlib
import numpy as np
FE = ["eff", "imb", "dd", "retest", "brk", "rej", "secs", "rate", "prior", "spread"]
NEW = {"eff", "imb", "dd", "retest", "brk", "rej"}
def groups(ev):
    for X in (5, 10, 15):
        for sub in ("BEG", "END"):
            g = [e for e in ev if e["X"] == X and (sub == "BEG" or (e["prior"] == e["prior"] and e["prior"] >= 30))]
            yield f"X{X} {sub}", g
def auc(p, n):
    p = np.asarray(p); n = np.asarray(n)
    if len(p) == 0 or len(n) == 0: return np.nan
    allv = np.r_[p, n]; r = allv.argsort().argsort().astype(float) + 1
    # tie-average ranks
    _, inv, cnt = np.unique(allv, return_inverse=True, return_counts=True); s = np.bincount(inv, r) / cnt; r = s[inv]
    return (r[:len(p)].sum() - len(p) * (len(p) + 1) / 2) / (len(p) * len(n))
def col(g, f): return np.array([e[f] for e in g], float)
def design(g, m):
    X = np.column_stack([col(g, f) for f in FE]); X = np.where(np.isfinite(X), X, np.array(m["mu"])); return (X - m["mu"]) / m["sd"]
def fit(X, y, it=3000, lr=0.1, l2=1e-3):
    Xb = np.c_[np.ones(len(X)), X]; w = np.zeros(Xb.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-Xb @ w)); w -= lr * (Xb.T @ (p - y) / len(y) + l2 * np.r_[0, w[1:]])
    return w
def score(g, m): return np.c_[np.ones(len(g)), design(g, m)] @ np.array(m["w"])
def boot_ci(g, sel, n=1000, seed=7):
    days = sorted(set(e["date"] for e in g)); rng = np.random.default_rng(seed)
    by = {d: [0.0, 0] for d in days}
    for e, s in zip(g, sel):
        if s: by[e["date"]][0] += e["pnl"]; by[e["date"]][1] += 1
    tot = np.array([by[d][0] for d in days]); cnt = np.array([by[d][1] for d in days]); out = []
    for _ in range(n):
        i = rng.integers(0, len(days), len(days)); c = cnt[i].sum(); out.append(tot[i].sum() / c if c else 0)
    return np.percentile(out, [2.5, 97.5])
mode = sys.argv[1]
if mode == "dev":
    d = json.load(open("ev_2024.json")); ev = d["events"]; ndays = d["days"]; model = {}
    print(f"# 2024 development ({ndays} days)\n")
    print("## Base rates against the random-walk benchmark\n\n| Group | Events | Per day | Success | Fail | Unresolved | Success rate (resolved) | Random-walk benchmark | Mean executable pips/event | Pips/day if every event traded |\n|---|---|---|---|---|---|---|---|---|---|")
    for k, g in groups(ev):
        S = sum(e["lab"] == "S" for e in g); F = sum(e["lab"] == "F" for e in g); U = len(g) - S - F
        print(f"| {k} | {len(g)} | {len(g)/ndays:.1f} | {S} | {F} | {U} | {S/max(S+F,1):.3f} | {np.mean([e['bench'] for e in g if e['lab']!='U']):.3f} | {np.mean([e['pnl'] for e in g]):+.2f} | {sum(e['pnl'] for e in g)/ndays:+.1f} |")
    for k, g in groups(ev):
        r = [e for e in g if e["lab"] != "U"]; y = np.array([e["lab"] == "S" for e in r]); m = dict(dirs={}, thr={})
        print(f"\n## {k}: SUCCESS vs FAIL ({y.sum()} vs {(~y).sum()})\n\n| Feature | Family | AUC (2024 direction) | Direction | Top-quintile success | Top-quintile mean pips | Bottom-quintile success |\n|---|---|---|---|---|---|---|")
        for f in FE:
            v = col(r, f); ok = np.isfinite(v); a = auc(v[ok & y], v[ok & ~y]); s = 1 if a >= 0.5 else -1; m["dirs"][f] = s
            vv = s * v; thr = float(np.nanpercentile(vv, 80)); lo = float(np.nanpercentile(vv, 20)); m["thr"][f] = thr
            top = ok & (vv >= thr); bot = ok & (vv <= lo)
            print(f"| {f} | {'new' if f in NEW else 'reference'} | {max(a, 1-a):.3f} | {'+' if s>0 else '−'} | {y[top].mean():.3f} | {np.mean([e['pnl'] for e, t in zip(r, top) if t]):+.2f} | {y[bot].mean():.3f} |")
        mu = [float(np.nanmean(col(r, f))) for f in FE]; m["mu"] = mu
        Xr = np.column_stack([col(r, f) for f in FE]); Xr = np.where(np.isfinite(Xr), Xr, np.array(mu)); m["sd"] = [float(x) if x > 0 else 1.0 for x in Xr.std(0)]
        m["w"] = fit(design(r, m), y.astype(float)).tolist(); sc = score(r, m); m["sthr"] = float(np.percentile(sc, 80))
        top = sc >= m["sthr"]
        print(f"\nLogistic (all features), in-sample 2024 AUC {auc(sc[y], sc[~y]):.3f}; top quintile success {y[top].mean():.3f}, mean pips {np.mean([e['pnl'] for e, t in zip(r, top) if t]):+.2f}")
        model[k] = m
    json.dump(model, open("model_2024.json", "w"), indent=1)
    print("\nmodel_2024.json sha256", hashlib.sha256(open("model_2024.json", "rb").read()).hexdigest())
else:
    model = json.load(open("model_2024.json")); d = json.load(open("ev_2025.json")); ev = d["events"]; ndays = d["days"]
    print(f"# 2025 validation ({ndays} days), frozen model sha256 {hashlib.sha256(open('model_2024.json','rb').read()).hexdigest()[:12]}\n")
    print("## Base rates\n\n| Group | Events | Per day | Success rate (resolved) | Random-walk benchmark | Mean executable pips/event |\n|---|---|---|---|---|---|")
    for k, g in groups(ev):
        S = sum(e["lab"] == "S" for e in g); F = sum(e["lab"] == "F" for e in g)
        print(f"| {k} | {len(g)} | {len(g)/ndays:.1f} | {S/max(S+F,1):.3f} | {np.mean([e['bench'] for e in g if e['lab']!='U']):.3f} | {np.mean([e['pnl'] for e in g]):+.2f} |")
    print("\n## Frozen tests (PASS = AUC ≥ 0.60 and top-quintile mean pips > 0 with 95% day-bootstrap lower bound > 0)\n\n| Group | Feature | AUC 2025 (frozen direction) | Top-quintile events | Per day | Success | Mean pips | 95% CI | Pips/day | Verdict |\n|---|---|---|---|---|---|---|---|---|---|")
    for k, g in groups(ev):
        m = model[k]; r = [e for e in g if e["lab"] != "U"]; y = np.array([e["lab"] == "S" for e in r])
        for f in FE + ["logistic"]:
            if f == "logistic":
                vr = score(r, m); va = score(g, m); thr = m["sthr"]
            else:
                vr = m["dirs"][f] * col(r, f); va = m["dirs"][f] * col(g, f); thr = m["thr"][f]
            ok = np.isfinite(vr); a = auc(vr[ok & y], vr[ok & ~y]); sel = np.isfinite(va) & (va >= thr)
            pn = [e["pnl"] for e, s in zip(g, sel) if s]; ci = boot_ci(g, sel) if pn else (np.nan, np.nan)
            sr = np.mean([e["lab"] == "S" for e, s in zip(g, sel) if s and e["lab"] != "U"]) if pn else np.nan
            ver = "PASS" if (a >= 0.60 and pn and np.mean(pn) > 0 and ci[0] > 0) else "fail"
            print(f"| {k} | {f} | {a:.3f} | {len(pn)} | {len(pn)/ndays:.1f} | {sr:.3f} | {np.mean(pn) if pn else float('nan'):+.2f} | {ci[0]:+.2f} to {ci[1]:+.2f} | {sum(pn)/ndays:+.1f} | {ver} |")
