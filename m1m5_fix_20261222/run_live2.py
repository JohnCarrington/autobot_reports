import sys, json, datetime as dt
sys.path.insert(0, '/home/autobot/research/mixed_tf_20261222')
exec(open('/home/autobot/research/mixed_tf_20261222/run_live.py').read().split("out = {}")[0])
import fix, fix2
U = dt.timezone.utc; st = dt.datetime(2026, 12, 15, tzinfo=U).timestamp(); L = [l for l in legs if l[0] >= st]
out = {}
for c in fix2.configs():
    allt = [t for t in fix2.run(P, c) if t["t1"] > st]; out[c["name"]] = allt
old = {k: [t for t in fix.run(P, dict(name=k, xtra=k[2:]) if k != "B" else dict(name="B")) if t["t1"] > st] for k in ("B", "B+R1", "B+R2", "B+X5")}
for k in old: assert [(t["t0"], t["pips"]) for t in old[k]] == [(t["t0"], t["pips"]) for t in out[k] if not t.get("shadow")], k
print("Unblocked variants reproduce b2e2c9e trade for trade.\n")
print("| Config | 22 Dec net (marked) | 15–21 Dec net | Entry delay median | Premature exits | Unnecessary trades | Trades | Same-direction entries refused (shadow) | Shadow losses = retained | Shadow wins = continuation missed | Opposite trades taken during a block | Opposite signals refused by context during a block (shadow net) |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
for k, allt in out.items():
    tr = [t for t in allt if not t.get("shadow")]; sh = [t for t in allt if t.get("shadow")]
    mtm = daily_mtm(tr, P[0]["1m"], st); ms = measure(tr, L, mids)
    same = [t for t in sh if t["kind"] == "same"]; opp = [t for t in sh if t["kind"] != "same"]; ob = [t for t in tr if t.get("during_block")]
    ed = ms["entry_delay_median"]
    print(f"| {k} | {mtm.get('2026-12-22',0):+.1f} | {sum(v for d,v in mtm.items() if d!='2026-12-22'):+.1f} | {'' if ed is None else round(ed,1)} | {ms['premature_exits']} | {ms['unnecessary']} | {len(tr)} | {len(same)} | {-sum(t['pips'] for t in same if t['pips']<0):.1f} | {sum(t['pips'] for t in same if t['pips']>0):.1f} | {len(ob)} ({sum(t['pips'] for t in ob):+.1f}) | {len(opp)} ({sum(t['pips'] for t in opp):+.1f}) |")
json.dump(out, open('out_live2.json', 'w'), default=float)
