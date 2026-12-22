import sys, json, datetime as dt
sys.path.insert(0, '/home/autobot/research/mixed_tf_20261222')
src = open('/home/autobot/research/mixed_tf_20261222/run_live.py').read().split("out = {}")[0]
exec(src)
import mtf, fix
U = dt.timezone.utc; st = dt.datetime(2026, 12, 15, tzinfo=U).timestamp()
L = [l for l in legs if l[0] >= st]
ref = [t for t in mtf.run(P, dict(name="x", fam="M1+M5", ctx="C1", exit="X200")) if t["t1"] > st]
rows = {}; out = {}
for c in fix.configs():
    tr = [t for t in fix.run(P, c) if t["t1"] > st]; out[c["name"]] = tr
    mtm = daily_mtm(tr, P[0]["1m"], st); ms = measure(tr, L, mids)
    rows[c["name"]] = dict(d22=mtm.get('2026-12-22', 0), rest=sum(v for k, v in mtm.items() if k != '2026-12-22'),
                          n22=sum(1 for t in tr if dt.datetime.fromtimestamp(t["t0"], U).date().isoformat() == '2026-12-22'), **ms, n=len(tr))
print("Base reproduces 1359a21 M1+M5 C1/X200 trade for trade:", [(t['t0'], t['pips']) for t in ref] == [(t['t0'], t['pips']) for t in out['B']])
b = rows["B"]
print("| Config | 22 Dec net (marked) | Δ vs B | 22 Dec trades | 15–21 Dec net | Δ vs B | Entry delay median | Δ | Premature exits | Δ | Unnecessary trades | Δ | Trades |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for k, r in rows.items():
    ed = r['entry_delay_median']; bd = b['entry_delay_median']
    print(f"| {k} | {r['d22']:+.1f} | {r['d22']-b['d22']:+.1f} | {r['n22']} | {r['rest']:+.1f} | {r['rest']-b['rest']:+.1f} | {ed:.1f} | {ed-bd:+.1f} | {r['premature_exits']} | {r['premature_exits']-b['premature_exits']:+d} | {r['unnecessary']} | {r['unnecessary']-b['unnecessary']:+d} | {r['n']} |")
json.dump(out, open('out_live.json', 'w'), default=float)
