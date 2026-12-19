"""Real bid/ask input through existing AutoBot MarketHours, Boundaries,
Candle/build_from and the new read-only feed. No trading simulation.
"""
import csv,gzip,hashlib,json,sys
from pathlib import Path
from datetime import datetime,timedelta,timezone
from decimal import Decimal as D
from collections import Counter
from broker_feed import BrokerFeed
from protected_context import ProviderContext
from hourly_range import HourlyRangeProvider
from prices.model import Candle,Tick,build_from
from prices.calendar import Boundaries,MarketHours
from planner import structure
from diagnose import cfg
ROOT=Path(sys.argv[1]); OUT=Path(__file__).resolve().parents[1]/"validation"
TF=("1w","1d","4h","1h","5m");WARM_END="2026-01-05";UTC=timezone.utc
def main():
    settings,_=cfg();hours=MarketHours(settings.market_hours);bounds=Boundaries(settings.candles,hours)
    c=ProviderContext(settings.market.points_per_pip,settings,structure);f=BrokerFeed(c,bounds);range_provider=HourlyRangeProvider(c,settings)
    groups={};current=None;counts=Counter();events=Counter();coverage=Counter();examples=[]
    cached={};last=None;old_m5=None
    def close_m5(t):
        nonlocal current
        k,o,h,l,cl,bo,bh,bl,bc=current
        m=Candle("5m",k,k+timedelta(minutes=5),o,h,l,cl,bo,bh,bl,bc)
        for tf in TF[:-1]:
            key=bounds.bucket(tf,k)
            if tf in groups and groups[tf][0]!=key:
                (a,b),parts=groups.pop(tf)
                cb=build_from(tf,a,b,parts,bounds.expected_parts(a,b))
                f.completed_candle(cb,t);counts[tf]+=1
                if tf=="1h":range_provider.received_hourly(cb)
                coverage[(tf,"complete" if cb.parts==cb.expected_parts else "partial")]+=1
            if tf not in groups:groups[tf]=(key,[])
            groups[tf][1].append(m)
        f.completed_candle(m,t);counts["5m"]+=1
        # Flush completed aggregates at their actual boundary, not one extra
        # 5m bar later. At a gap their receipt is the first observed next tick.
        for tf in TF[:-1]:
            if tf in groups and groups[tf][0][1]<=t:
                (a,b),parts=groups.pop(tf)
                cb=build_from(tf,a,b,parts,bounds.expected_parts(a,b))
                f.completed_candle(cb,t);counts[tf]+=1
                if tf=="1h":range_provider.received_hourly(cb)
                coverage[(tf,"complete" if cb.parts==cb.expected_parts else "partial")]+=1
        if range_provider.received_m5(m,t):counts["existing_h1_range_observations"]+=1
        if t.date().isoformat()<WARM_END:
            f.closed_price_observation(m,t)
        else:
            s=c.snapshot()
            if s["4h"]["dominant_direction"]!="unresolved" and s["1h"]["dominant_direction"]!="unresolved":
                counts["h4_h1_both_known"]+=1
                if s["4h"]["dominant_direction"]!=s["1h"]["dominant_direction"]:
                    counts["h4_h1_opposed"]+=1
                    if len(examples)<4:examples.append(dict(time=t.isoformat(),h4=s["4h"]["dominant_direction"],h1=s["1h"]["dominant_direction"]))
    for ent in json.loads((ROOT/"contextual_diagnostic_source/manifest_subset.json").read_text()):
        day=ent["date_naive"];p=ROOT/("strategy_warm_archive" if day<WARM_END else "strategy_tick_diagnostic_data")/ent["gzip_file"]
        assert hashlib.sha256(p.read_bytes()).hexdigest()==ent["gzip_sha256"]
        offset=timedelta(hours=5 if day<"2026-01-01" else 0)
        n=0
        with gzip.open(p,"rt") as fi:
            for r in csv.DictReader(fi):
                n+=1;counts["read"]+=1
                t=datetime.fromisoformat(r["timestamp"]).replace(tzinfo=UTC)+offset
                assert last is None or t>=last;last=t
                k=t.replace(minute=t.minute//5*5,second=0,microsecond=0)
                if k not in cached:cached[k]=hours.is_open(k)
                if not cached[k]:counts["out_of_market"]+=1;continue
                buy=D(r["ask"])*10000;sell=D(r["bid"])*10000
                if current is None or current[0]!=k:
                    if current is not None:
                        if k>current[0]+timedelta(minutes=5):f.gap(t);counts["gaps"]+=1
                        close_m5(t)
                    current=[k,buy,buy,buy,buy,sell,sell,sell,sell]
                else:
                    current[2]=max(current[2],buy);current[3]=min(current[3],buy);current[4]=buy
                    current[6]=max(current[6],sell);current[7]=min(current[7],sell);current[8]=sell
                if day>=WARM_END:
                    # Check selected direction state before/after every quote.
                    before=tuple((v.last.direction if v.last else None) for v in c.providers.values())+tuple(e.direction for e in c.engines.values())
                    ev=f.tick(Tick(t,buy,sell))
                    after=tuple((v.last.direction if v.last else None) for v in c.providers.values())+tuple(e.direction for e in c.engines.values())
                    assert before==after
                    counts["quotes_watcher"]+=1
                    for e in ev:events[(e.timeframe,e.kind)]+=1
        assert n==ent["tick_count"]
        print(day,n,dict(counts),flush=True)
    result=dict(counts=dict(counts),bar_quality={str(k):v for k,v in coverage.items()},
                quote_events={str(k):v for k,v in events.items()},examples=examples,
                final={tf:dict(direction=s["dominant_direction"],source=s["selected_source"]) for tf,s in c.snapshot().items()})
    OUT.mkdir(exist_ok=True);(OUT/"broker_feed_validation.json").write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result,indent=2))
if __name__=="__main__":main()
