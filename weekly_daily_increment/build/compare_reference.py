"""Compare both unretuned routes to frozen multi-day H4 reference movements.
H4 labels are NOT ground truth for weekly/daily. No trade simulation.
"""
from datetime import datetime as DT
from decimal import Decimal as D
from pathlib import Path
from collections import Counter
import csv,json,statistics,sys

root=Path(__file__).resolve().parents[1]
rows=json.loads((root/"validation/provider_ledger.json").read_text())
with Path(sys.argv[1]).open() as f:refs=list(csv.DictReader(f))
refs=[dict(name=r["leg"],direction=r["direction"].lower(),
           start=DT.fromisoformat(r["start_h4_end_utc"]),end=DT.fromisoformat(r["end_h4_end_utc"]),
           price=D(r["start_price"])*10000) for r in refs]
def run(tf,col):
    rr=[r|{"at":DT.fromisoformat(r["time"])} for r in rows if r["tf"]==tf]
    matched=[];against=0;correct=0;unknown=0;opposing_changes=0;minutes=Counter()
    for ref in refs:
        # Only assessments available at the time are compared. Hindsight
        # labels are externally given, no parameter fitting.
        points=[r for r in rr if ref["start"]<=r["at"]<ref["end"]]
        earlier=[r for r in rr if r["at"]<ref["start"]]
        current=earlier[-1][col] if earlier else "unresolved"
        last=ref["start"];match=None
        if current==ref["direction"]:match=(0,None)
        for p in points:
            minutes["correct" if current==ref["direction"] else "unresolved" if current=="unresolved" else "against"]+=(p["at"]-last).total_seconds()/60
            if p[col]==ref["direction"] and match is None:
                # The close proxy is only available with the new assessment.
                match=((p["at"]-ref["start"]).total_seconds()/60,
                    float((D(p["close"])-ref["price"])*(1 if ref["direction"]=="up" else -1)))
            if p[col]!=current and p[col] not in ("unresolved",ref["direction"]):opposing_changes+=1
            current=p[col];last=p["at"]
            if current==ref["direction"]:correct+=1
            elif current=="unresolved":unknown+=1
            else:against+=1
        minutes["correct" if current==ref["direction"] else "unresolved" if current=="unresolved" else "against"]+=(ref["end"]-last).total_seconds()/60
        matched.append(dict(leg=ref["name"],direction=ref["direction"],matched=match is not None,
                            delay_minutes=match[0] if match else None,close_displacement_pips=match[1] if match else None))
    # Zero delay if already aligned, with no invented price at reference extreme.
    dp=[x["close_displacement_pips"] for x in matched if x["close_displacement_pips"] is not None]
    return dict(matched=sum(x["matched"] for x in matched),legs=len(matched),missed=sum(not x["matched"] for x in matched),
                median_delay_minutes=statistics.median([x["delay_minutes"] for x in matched if x["matched"]]) if any(x["matched"] for x in matched) else None,
                median_close_displacement_pips=statistics.median(dp) if dp else None,other_opposing_direction_changes=opposing_changes,
                assessment_counts=dict(correct=correct,opposed=against,unresolved=unknown),
                time_minutes=dict(minutes),per_leg=matched)
out={tf:{col:run(tf,col) for col in ("direction","native_c1")} for tf in ("1w","1d")}
(root/"validation/frozen_h4_reference_comparison.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps({tf:{col:{k:v for k,v in vals.items() if k!="per_leg"} for col,vals in cs.items()} for tf,cs in out.items()},indent=2))
