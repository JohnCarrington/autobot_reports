"""AutoBot's indicator formulas (prices/indicators.py) on float arrays; parity checked in parity.py."""
import numpy as np
NaN = float('nan')
def ema(x, p):
    out = np.full(len(x), NaN)
    if len(x) < p: return out
    k = 2.0 / (p + 1); e = float(np.mean(x[:p])); out[p - 1] = e
    for i in range(p, len(x)): e = e + (x[i] - e) * k; out[i] = e
    return out
def macd(x, f, s, sg):
    F, S = ema(x, f), ema(x, s); line = np.full(len(x), NaN); line[s - 1:] = F[s - 1:] - S[s - 1:]
    sig = np.full(len(x), NaN); sig[s - 1:] = ema(line[s - 1:], sg)
    return line, sig, line - sig
def rsi(x, p):
    out = np.full(len(x), NaN)
    if len(x) <= p: return out
    d = np.diff(x); g = np.maximum(d, 0); l = np.maximum(-d, 0)
    G = g[:p].mean(); L = l[:p].mean()
    v = lambda G, L: (50.0 if G == 0 else 100.0) if L == 0 else 100 - 100 / (1 + G / L)
    out[p] = v(G, L)
    for i in range(p, len(d)):
        G = (G * (p - 1) + g[i]) / p; L = (L * (p - 1) + l[i]) / p; out[i + 1] = v(G, L)
    return out
def boll(x, p, k):
    out_u = np.full(len(x), NaN); out_l = np.full(len(x), NaN); out_m = np.full(len(x), NaN)
    if len(x) < p: return out_m, out_u, out_l
    w = np.lib.stride_tricks.sliding_window_view(x, p); m = w.mean(1); sd = w.std(1)
    out_m[p - 1:] = m; out_u[p - 1:] = m + k * sd; out_l[p - 1:] = m - k * sd
    return out_m, out_u, out_l
def all_ind(c):
    d = {f"e{p}": ema(c, p) for p in (7, 13, 21, 100, 200)}
    d["macd"], d["sig"], d["hist"] = macd(c, 35, 45, 30)
    d["rsi"] = rsi(c, 3); d["bbm"], d["bbu"], d["bbl"] = boll(c, 20, 2)
    return d
