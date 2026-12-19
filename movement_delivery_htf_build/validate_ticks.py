"""Real bid/ask archive validation of the shared quote watcher.

Source manifest and timestamp normalization from the existing archived
tick-diagnostic reproduction. UTC diagnostic buckets; no synthetic ticks.
Warm the recognizers from real quotes; feed every quote on the test days.
No trades. No pretend weekly direction on short history.
"""
import csv, gzip, hashlib, json
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from pathlib import Path
import sys
from recognition_context import RecognitionContext

ROOT=Path(sys.argv[1]).resolve()
MAN=ROOT/"contextual_diagnostic_source"/"manifest_subset.json"
OUT=Path(__file__).resolve().parent/"validation"
UTC=timezone.utc
TF=("1w","1d","4h","1h","5m")
WARM_END="2026-01-05"
# Diagnostic UTC candle boundaries, not the broker UK calendar.
def ends(t):
    midnight=t.replace(hour=0,minute=0,second=0,microsecond=0)
    return {"1w":midnight-timedelta(days=(midnight.weekday()+1)%7)+timedelta(days=7),
            "1d":midnight+timedelta(days=1),
            "4h":t.replace(hour=t.hour//4*4,minute=0,second=0,microsecond=0)+timedelta(hours=4),
            "1h":t.replace(minute=0,second=0,microsecond=0)+timedelta(hours=1),
            "5m":t.replace(minute=t.minute//5*5,second=0,microsecond=0)+timedelta(minutes=5)}
def main():
    c=RecognitionContext(1)
    groups={};counts=Counter();observed=Counter();opposed=Counter();event_counts=Counter();examples=[]; skipped=0
    last=None;prev_epoch=None;processed_after_warm=0;all_quotes=0
    # Real market hours reuse exact existing policy from the prior harness.
    sys.path.insert(0,str(ROOT/"contextual_diagnostic_source"))
    from diagnose import cfg
    from prices.calendar import MarketHours
    settings,_=cfg();hours=MarketHours(settings.market_hours);cached={}
    for entry in json.loads(MAN.read_text()):
        day=entry["date_naive"]
        file=ROOT/("strategy_warm_archive" if day<WARM_END else "strategy_tick_diagnostic_data")/entry["gzip_file"]
        assert hashlib.sha256(file.read_bytes()).hexdigest()==entry["gzip_sha256"]
        offset=timedelta(hours=5 if day<"2026-01-01" else 0)
        n=0
        with gzip.open(file,"rt") as fh:
            for r in csv.DictReader(fh):
                n+=1;all_quotes+=1
                t=datetime.fromisoformat(r["timestamp"]).replace(tzinfo=UTC)+offset
                if last is not None:assert t>=last
                last=t
                part=t.replace(minute=t.minute//5*5,second=0,microsecond=0)
                if part not in cached:cached[part]=hours.is_open(part)
                if not cached[part]:skipped+=1;continue
                sell=D(r["bid"])*10000;buy=D(r["ask"])*10000
                current=ends(t)
                if prev_epoch is None or current["5m"]!=prev_epoch["5m"]:
                    # Any absent M5 bucket indicates a discontinuity in quote
                    # observation, not a claim of a structural invalidation.
                    if prev_epoch and current["5m"]>prev_epoch["5m"]+timedelta(minutes=5):
                        c.quote_gap(t);counts["quote_discontinuities"]+=1
                    for tf in TF:
                        old=groups.get(tf)
                        if old is not None and old[0]!=current[tf]:
                            end,o,h,l,cl=old
                            ev=c.completed(tf,end=end,known_at=t,open=o,high=h,low=l,close=cl)
                            counts[tf]+=1
                            for row in ev:
                                if row["kind"]=="state":event_counts[(tf,"confirmed_state")]+=1
                            if tf=="5m" and day<WARM_END:
                                c.observed_bar(known_at=t,high=h,low=l,close=cl)
                            groups.pop(tf)
                    prev_epoch=current
                else:
                    current=prev_epoch
                for tf in TF:
                    old=groups.get(tf)
                    if old is None:groups[tf]=[current[tf],sell,sell,sell,sell]
                    else:
                        old[2]=max(old[2],sell);old[3]=min(old[3],sell);old[4]=sell
                if day>=WARM_END:
                    # Every usable real quote is delivered, with no inferred
                    # order of highs and lows and no arbitrary timing gates.
                    before=tuple(e.direction for e in c.engines.values())
                    ev=c.quote(t,buy=buy,sell=sell)
                    after=tuple(e.direction for e in c.engines.values())
                    assert before==after
                    processed_after_warm+=1
                    for row in ev:
                        event_counts[(row.timeframe,row.kind)]+=1
                    # Inspect actual structural opposition at a fixed record
                    # frequency (every 5m close); this does not drive trading.
                    if c.last_observation and (counts["5m"]!=counts.get("last_inspected",0)):
                        counts["last_inspected"]=counts["5m"]
                        s=c.snapshot()
                        for tf in TF:
                            observed[(tf,"known")]+=bool(s[tf]["last_established"])
                            for parent,v in s[tf]["relative_to_parents"].items():
                                if v!="unknown":observed[(parent,tf)]+=1
                                if v=="opposed":
                                    opposed[(parent,tf)]+=1
                                    if len(examples)<8 and tf=="1h":
                                        examples.append(dict(time=t.isoformat(),parent=parent,parent_direction=s[parent]["last_established"],h1=s["1h"]["last_established"],h1_phase=s["1h"]["phase_evidence"]))
        assert n==entry["tick_count"]
        print(day,"read",n,"completed",dict(counts),flush=True)
    # Do not force a not-yet-finished final bar or assume its final close.
    summary=dict(source_manifest_sha256=hashlib.sha256(MAN.read_bytes()).hexdigest(),quotes_read=all_quotes,outside_market=skipped,
                 archived_quote_observations=processed_after_warm,completed={tf:counts[tf] for tf in TF},
                 established_state_events={tf:len(c.engines[tf].states) for tf in TF},
                 known_bars={tf:sum(bool(x["direction"]) for x in c.engines[tf].bar_states) for tf in TF},
                 warning_count={tf:len(c.engines[tf].warnings) for tf in TF},
                 quote_discontinuities=counts["quote_discontinuities"],
                 event_counts={str(k):v for k,v in event_counts.items()},
                 opposing_samples={str(k):v for k,v in opposed.items()},
                 known_samples={str(k):v for k,v in observed.items()},examples=examples,
                 timeframe_sequence={tf:{k:v["sequence"] for k,v in c.snapshot()[tf]["swing_order"].items()} for tf in TF},
                 established_directions={tf:c.engines[tf].direction for tf in TF})
    OUT.mkdir(exist_ok=True);(OUT/"real_tick_validation.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2),flush=True)
if __name__=="__main__":main()
