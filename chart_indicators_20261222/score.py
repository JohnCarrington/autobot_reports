import json, sys, datetime as dt
B = json.load(open('/home/autobot/research/dominant_moves_20261222/out/bench_archive.json'))
d = json.load(open(sys.argv[1])); days = d["days"]; U = dt.timezone.utc
print("| Config | Trades | Trades/day | Net pips | Net/day | Losing days | Max drawdown | Winning trades | Net ÷ sustained leg pips |\n|---|---|---|---|---|---|---|---|---|")
for k, tr in d["trades"].items():
    daily = {x: 0.0 for x in days}; eq = pk = dd = 0; w = 0
    for t in sorted(tr, key=lambda t: t["t1"]):
        x = dt.datetime.fromtimestamp(t["t1"], U).date().isoformat(); daily[x] = daily.get(x, 0) + t["pips"]
        eq += t["pips"]; pk = max(pk, eq); dd = max(dd, pk - eq); w += t["pips"] > 0
    net = sum(daily.values()); lose = sum(1 for x in days if daily.get(x, 0) < 0); sus = sum(B[x]["sustained"] for x in days if x in B)
    print(f"| {k} | {len(tr)} | {len(tr)/len(days):.1f} | {net:+.1f} | {net/len(days):+.2f} | {lose} ({100*lose/len(days):.0f}%) | {dd:.1f} | {100*w/max(len(tr),1):.0f}% | {100*net/sus:+.1f}% |")
print(f"\n{len(days)} days")
