"""Recognition-only test on the verbatim pinned UTC-mid OHLC archive.
No strategy/entry/exit replay, no P&L. No estimated intra-candle quote path.
The Jan-Feb 2026 raw M5 files are an additional chronological reproduction
block, not unseen prices relative to prior H4 research.
"""
import csv, json, hashlib, sys
from datetime import datetime,timedelta,timezone
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D
from protected_context import ProviderContext
from recognition_context import RecognitionContext
from planner import structure
from diagnose import cfg

ROOT=Path(__file__).resolve().parents[1]
UTC=timezone.utc
DAILY=ROOT/"input"/"GBPUSD_D1_archive_ext_v2.csv"
assert hashlib.sha256(DAILY.read_bytes()).hexdigest()=="1b19f00d1b8181b0b0e0dd678a9a0346a1838766b0f4dcd6509056ffedd7be86"
def prices(r):return {k:D(r[k]) for k in ("open","high","low","close")}
def aggregate(values):return dict(open=values[0]["open"],high=max(x["high"] for x in values),low=min(x["low"] for x in values),close=values[-1]["close"])
def inputs():
    daily=[]
    with DAILY.open() as f:
        for r in csv.DictReader(f):
            day=datetime.fromisoformat(r["date"]).replace(tzinfo=UTC)
            daily.append((day+timedelta(days=1),prices(r)))
    details=[]
    for p in sorted((ROOT/"input"/"2026").glob("*.csv")):
        with p.open() as f:
            rs=list(csv.DictReader(f))
        assert rs and all(datetime.fromisoformat(x["timestamp"]).date().isoformat()==p.stem for x in rs)
        assert all(datetime.fromisoformat(x["timestamp"])<datetime.fromisoformat(y["timestamp"]) for x,y in zip(rs,rs[1:]))
        day=datetime.fromisoformat(p.stem).replace(tzinfo=UTC)
        daily.append((day+timedelta(days=1),aggregate([prices(x) for x in rs])))
        details.append(dict(date=p.stem,rows=len(rs),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    assert all(a[0]<b[0] for a,b in zip(daily,daily[1:]))
    groups=defaultdict(list)
    for end,b in daily:
        # Source trading week starts Sunday UTC, last daily row arrives Sat 00.
        t=end-timedelta(microseconds=1); sunday=t.replace(hour=0,minute=0,second=0,microsecond=0)-timedelta(days=(t.weekday()+1)%7)
        groups[sunday].append((end,b))
    weekly=[]
    incomplete=[]
    for start,bs in sorted(groups.items()):
        # The supplied archive is UTC-midnight, and cannot verify missing M5
        # bars within a day. Expose gaps rather than pretend full weeks.
        dates={(end-timedelta(microseconds=1)).weekday() for end,_ in bs}
        if not set(range(5)).issubset(dates):
            incomplete.append(start.isoformat());continue
        if max(e for e,_ in bs)<start+timedelta(days=6):continue
        end=start+timedelta(days=6)
        weekly.append((end,aggregate([b for _,b in bs])))
    # Same timestamp higher-frame evidence first. Provider publication time is
    # the latest required bar availability, never inferred turning time.
    seq=sorted([(end,0,"1w",b) for end,b in weekly]+[(end,1,"1d",b) for end,b in daily])
    return seq,details,incomplete

def run(seq,limit=None):
    settings,_=cfg()
    c=ProviderContext(1,settings,structure,timeframes=("1w","1d"))
    native=RecognitionContext(1,timeframes=("1w","1d"))
    ledger=[]
    for i,(end,_,tf,b) in enumerate(seq):
        if limit is not None and i>=limit:break
        c.completed(tf,end=end,known_at=end,**b);native.completed(tf,end=end,known_at=end,**b)
        # Historical OHLC is the actual completed low-resolution source, not a
        # succession of synthetic ticks.
        if tf=="1d":
            c.observed_bar(known_at=end,high=b["high"],low=b["low"],close=b["close"])
            native.observed_bar(known_at=end,high=b["high"],low=b["low"],close=b["close"])
        s=c.snapshot(); n=native.snapshot()
        d=c.providers[tf].last
        assert s[tf]["dominant_direction"]==d.direction
        assert d.direction=="unresolved" or s[tf]["last_established"]==d.direction,(tf,end,d,s[tf])
        assert d.direction=="unresolved" or s[tf]["local_position"]!="invalidated",(tf,end,d)
        ledger.append(dict(time=end.isoformat(),tf=tf,direction=d.direction,sequence=d.observed,change=d.change,
                           close=str(b["close"]),protected=str(d.protected.price) if d.protected else None,
                           protection_known=d.protected.known.isoformat() if d.protected else None,
                           confirmed=d.confirmation.isoformat() if d.confirmation else None,
                           native_c1=n[tf]["last_established"] or "unresolved",
                           parent=s["1w"]["dominant_direction"],daily=s["1d"]["dominant_direction"]))
    return ledger,c

def main():
    seq,detail,gaps=inputs(); rows,c=run(seq)
    for cut in (len(seq)//3,2*len(seq)//3,len(seq)-1):
        prefix,_=run(seq,cut);assert prefix==rows[:cut],cut
    results={}
    for tf in ("1w","1d"):
        results[tf]={}
        for name,cond in (("archive_2024_25",lambda r:r["time"]<"2026-01-02"),("raw_2026_jan_feb",lambda r:r["time"]>="2026-01-02")):
            part=[r for r in rows if r["tf"]==tf and cond(r)]
            results[tf][name]=dict(bars=len(part),provider=dict(Counter(r["direction"] for r in part)),native=dict(Counter(r["native_c1"] for r in part)),changes=dict(Counter(r["change"] for r in part)))
    result=dict(input_sha256=hashlib.sha256(DAILY.read_bytes()).hexdigest(),raw_2026_files=detail,
                incomplete_week_starts=gaps,prefix_checks=3,results=results,
                daily_opposes_weekly=sum(r["tf"]=="1d" and r["daily"]!="unresolved" and r["parent"]!="unresolved" and r["daily"]!=r["parent"] for r in rows),
                final={tf:{"direction":v["dominant_direction"],"sequence":c.providers[tf].last.observed,
                           "protected":str(v["protected"].price) if v["protected"] else None,
                           "phase":v["phase_evidence"]} for tf,v in c.snapshot().items()})
    out=ROOT/"validation";out.mkdir(exist_ok=True)
    (out/"provider_validation.json").write_text(json.dumps(result,indent=2)+"\n")
    (out/"provider_ledger.json").write_text(json.dumps(rows,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="raw_2026_files"},indent=2))
if __name__=="__main__":main()
