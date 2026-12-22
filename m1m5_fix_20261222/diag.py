import sys, datetime as dt
sys.path.insert(0, '/home/autobot/research/mixed_tf_20261222'); sys.path.insert(0, '/home/autobot/research/chart_indicators_20261222')
exec(open('/home/autobot/research/mixed_tf_20261222/run_live.py').read().split("legs = legs_of")[0].replace("from mtf import", "from mtf import FAM,"))
import numpy as np
C, I, idx, ready = P; m1 = C["1m"]; U = dt.timezone.utc
T0 = dt.datetime(2026,12,22,6,50,tzinfo=U).timestamp(); T1 = dt.datetime(2026,12,22,8,16,tzinfo=U).timestamp()
f = lambda t: dt.datetime.fromtimestamp(t, U).strftime('%H:%M')
d = I["1m"]; h = I["5m"]; c5 = C["5m"]["bc"]
print("| M1 close | bid close | FAST up | MOM up | M5 close (latest finished) | M5 EMA100 | M5 EMA200 | M5 above 100 | M5 above 200 | SELL still open |")
print("|---|---|---|---|---|---|---|---|---|---|")
for i in np.flatnonzero((m1["t"] + 60 > T0) & (m1["t"] + 60 <= T1)):
    j = idx["5m"][i]; fast = d["e7"][i] > d["e13"][i] > d["e21"][i] and m1["bc"][i] > d["e7"][i]; mom = d["hist"][i] > 0
    if (m1["t"][i] // 60) % 5 and not (fast and mom): continue
    print(f"| {f(m1['t'][i]+60)} | {m1['bc'][i]:.1f} | {'Y' if fast else '-'} | {'Y' if mom else '-'} | {c5[j]:.1f} | {h['e100'][j]:.1f} | {h['e200'][j]:.1f} | {'Y' if c5[j]>h['e100'][j] else '-'} | {'Y' if c5[j]>h['e200'][j] else '-'} | yes |")
