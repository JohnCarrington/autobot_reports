"""Causal recognition validation only. No strategy, order, fill or P&L replay.

Usage: python validate_history.py /path/to/c3_combination/input
Uses supplied archive-derived H4 histories. W/D are observed UTC aggregates
of those histories, not a reconstruction of broker calendar/completeness.
"""
from pathlib import Path
from datetime import timedelta
from collections import defaultdict, Counter
from decimal import Decimal as D
import csv, json, statistics, sys, hashlib
import c1, c2, c3, c3_mature
from recognition_context import RecognitionContext, utc

INPUT=Path(sys.argv[1])
OUT=Path(__file__).resolve().parent/"validation"
OUT.mkdir(exist_ok=True)
BLOCKS=("development","later","november_mid")

def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def rows(block):
    path=INPUT/((block+"_h4.csv") if block in ("development","later") else (block+".csv"))
    out=[]
    for r in read(path):
        b=c1.Bar.from_csv_row(r)
        out.append(dict(end=b.end,open=b.open,high=b.high,low=b.low,close=b.close,
                        observed_count=b.observed_count))
    return path,out

def aggregate(bars, tf):
    grouped=defaultdict(list)
    for b in bars:
        t=b["end"]-timedelta(microseconds=1)
        midnight=t.replace(hour=0,minute=0,second=0,microsecond=0)
        close=(midnight+timedelta(days=1) if tf=="1d" else
               midnight-timedelta(days=(midnight.weekday()+1)%7)+timedelta(days=7))
        grouped[close].append(b)
    out=[]
    for end,bs in sorted(grouped.items()):
        # Skip first potentially partial and final not-yet-finished bins.
        if end==min(grouped) or end>bars[-1]["end"]:continue
        out.append(dict(end=end,open=bs[0]["open"],high=max(b["high"] for b in bs),
                        low=min(b["low"] for b in bs),close=bs[-1]["close"],observed_count=None))
    return out

def replay_native(cls,bars):
    e=cls()
    for b in bars:e.update((c2.Bar if cls is c2.Engine else c1.Bar)(**b))
    return e

def key_state(r):
    return {k:v for k,v in r.items() if k!="confirmation_route"}

def replay_context(h4,cut=None):
    c=RecognitionContext(1,timeframes=("1w","1d","4h"))
    inputs={tf:b for tf,b in (("1w",aggregate(h4,"1w")),("1d",aggregate(h4,"1d")),("4h",h4))}
    ordered=sorted([(b["end"],n,tf,b) for n,(tf,bs) in enumerate(inputs.items()) for b in bs])
    opposing=0; observed=0; cases=[]; sequences=Counter()
    for end,n,tf,b in ordered:
        if cut is not None and end>cut:break
        c.completed(tf,known_at=end,**b)
        for rank, v in c._swing_order(tf).items():
            sequences[(tf,rank,v["sequence"])]+=1
        if tf=="4h":
            c.observed_bar(known_at=end,high=b["high"],low=b["low"],close=b["close"])
            s=c.snapshot()
            parent=s["1d"]["last_established"];local=s["4h"]["last_established"]
            if parent and local:
                observed+=1
                if parent!=local:
                    opposing+=1
                    if len(cases)<3:cases.append({"time":end.isoformat(),"daily":parent,"h4":local})
    return c,dict(daily_h4_both_known=observed,daily_h4_opposed=opposing,opposed_examples=cases, swing_sequence_counts={str(k):v for k,v in sequences.items()})

def metrics(e,refrows,labelrows):
    labels=[r["reference_direction"] for r in labelrows]
    assert len(labels)==len(e.bar_states)
    matched=[]
    for ref in refrows:
        m=next((s for s in e.states if s["anchor_time"]==ref["start_h4_end_utc"] and s["new_direction"]==ref["direction"] and utc(s["time"])<utc(ref["end_h4_end_utc"])),None)
        if m:matched.append((m,(utc(m["time"])-utc(ref["start_h4_end_utc"])).total_seconds()/86400))
    labelled=sum(bool(l) for l in labels);correct=sum(bool(l) and s["direction"]==l for l,s in zip(labels,e.bar_states))
    return dict(labelled=labelled,direction_agreement_pct=round(100*correct/labelled,2) if labelled else None,
                exact_matches=len(matched),reference_count=len(refrows),
                median_delay_days=round(statistics.median(x[1] for x in matched),2) if matched else None,
                other_noninitial_states=sum(s["reason"]!="initial observation" and not any(s==m for m,_ in matched) for s in e.states))

def describe(e):
    states=[{k:s.get(k) for k in ("time","new_direction","reason","campaign_origin","origin_value","confirmation_route")} for s in e.states]
    return dict(bars=len(e.bars), known=sum(bool(b["direction"]) for b in e.bar_states),
                pivots=dict(Counter(p["level"] for p in e.promotions)),
                F1=len(e.f1_history),F2=len(e.f2_history),states=states,
                warnings=len(getattr(e,"warnings",[])),
                restorations=sum(s["reason"].startswith("origin invalidation") for s in e.states))

def main():
    result={}
    for block in BLOCKS:
        path,bs=rows(block)
        native=replay_native(c1.Engine,bs)
        combined=replay_native(c3.Engine,bs)
        weak=replay_native(c2.Engine,bs)
        envelope=replay_native(c3.EnvelopeEngine,bs)
        mature=replay_native(c3_mature.MatureEngine,bs)
        integrated,relation=replay_context(bs)
        e=integrated.engines["4h"]
        # No change to C1 direction, F1/F2 or pivot events.
        assert [key_state(s) for s in e.states]==native.states,(block,"C1 state parity")
        assert e.promotions==native.promotions and e.f1_history==native.f1_history and e.f2_history==native.f2_history
        assert e.warnings==combined.warnings==envelope.warnings==mature.warnings
        assert [(r["side"],r["anchor_time"],r["time"],r["break_level"]) for r in e.warnings]==[(r["side"],r["anchor_time"],r["time"],r["reaction_price"]) for r in weak.f2_history]
        # Replay true prefixes (not only internal engine checkpoint).
        for cut in (bs[len(bs)//2]["end"],bs[-2]["end"]):
            prefix,_=replay_context(bs,cut)
            assert prefix.trace==[r for r in integrated.trace if utc(r["available_at"])<=cut],(block,"prefix")
        rec=dict(input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),archive_bars=len(bs),
                 h4_native_state_pivot_f1_f2_parity=True,c2_warning_parity=True,prefix_checks=2,
                 timeframe_context={tf:describe(x) for tf,x in integrated.engines.items()},
                 relation=relation,comparison={name:describe(x) for name,x in (("C1",native),("C2",weak),("C3-S",combined),("C3-E",envelope),("C3-M",mature))})
        if block!="november_mid":
            refs=read(INPUT/(block+"_reference.csv"));labs=read(INPUT/(block+"_expected_bars.csv"))
            rec["reference_metrics"]={name:metrics(x,refs,labs) for name,x in (("C1",native),("C2",weak),("C3-S",combined),("C3-E",envelope),("C3-M",mature))}
            exp=read(INPUT/(block+"_expected_events.csv"))
            # compare exact original reference event time, direction and origin
            # (different source CSV column spellings handled explicitly).
            if exp:
                assert [(s["time"],s["new_direction"],s["campaign_origin"],D(s["close"])) for s in native.states]==[(s["time"],s["new_direction"],s["campaign_origin"],D(s["close"])) for s in exp]
                rec["original_fixture_state_parity"]=True
        result[block]=rec
        (OUT/"historical_recognition.json").write_text(json.dumps(result,indent=2)+"\n")
        print(block, "H4",len(bs),"W/D/H4 bars/states",[(t,len(x.bars),len(x.states)) for t,x in integrated.engines.items()], "native parity OK", "warning",len(e.warnings),"relation",relation,flush=True)
        print("recognition metrics",rec.get("reference_metrics"),flush=True)
if __name__=="__main__":main()
